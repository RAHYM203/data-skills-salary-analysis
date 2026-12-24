"""Forecast the Indeed "Data & Analytics" index 12 weeks ahead.

Four models are compared in rolling-origin backtests. The last value is the baseline, and it is
published unless a model beats it under the rule in summarise().
"""
from __future__ import annotations

import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from .build import connect
from .models import save

HORIZON = 12
FIRST_ORIGIN = "2022-01-03"      # leaves about 100 weeks of history before the first forecast
STEP = 2                         # a new forecast every two weeks
ERROR_WINDOW = 104               # past weeks used to size the forecast ranges
YEAR_SLIGHT, YEAR_CLEAR = 0.05, 0.10   # a yearly change under 5% is "about the same", 5-10% is "slightly" higher or lower
MODELS = ("last value", "recent trend", "damped smoothing", "autoregressive")


def predict(name: str, log_index: np.ndarray) -> np.ndarray:
    steps = np.arange(1, HORIZON + 1)
    if name == "last value":
        return np.repeat(log_index[-1], HORIZON)
    if name == "recent trend":
        return log_index[-1] + steps * (log_index[-1] - log_index[-14]) / 13
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if name == "damped smoothing":
            fit = ExponentialSmoothing(log_index[-156:], trend="add", damped_trend=True,
                                       initialization_method="estimated").fit()
            return np.asarray(fit.forecast(HORIZON))
        changes = np.diff(log_index[-157:])
        fit = AutoReg(changes, lags=4).fit()
        return log_index[-1] + np.cumsum(fit.forecast(HORIZON))


def baseline_spread(log_index: np.ndarray, level: float) -> np.ndarray:
    """Half-width of the range for each horizon, from past h-week changes known at the origin."""
    window = log_index[-(ERROR_WINDOW + HORIZON):]
    return np.array([np.quantile(np.abs(window[h:] - window[:-h]), level) for h in range(1, HORIZON + 1)])


def backtest_country(args) -> pd.DataFrame:
    country, weeks, values = args
    log_index = np.log(values)
    first = int(np.searchsorted(weeks, np.datetime64(FIRST_ORIGIN)))
    rows = []
    for origin in range(first, len(values) - HORIZON, STEP):
        history, future = log_index[: origin + 1], log_index[origin + 1: origin + 1 + HORIZON]
        half80, half95 = baseline_spread(history, 0.80), baseline_spread(history, 0.95)
        for name in MODELS:
            path = predict(name, history)
            error = np.abs(np.exp(path) - np.exp(future))
            for h in range(HORIZON):
                rows.append((country, weeks[origin], name, h + 1, error[h], error[h] / np.exp(future[h]),
                             abs(path[h] - future[h]) <= half80[h], abs(path[h] - future[h]) <= half95[h]))
    return pd.DataFrame(rows, columns=["country", "origin", "model", "horizon", "abs_error", "pct_error", "in80", "in95"])


def block_bootstrap(difference: np.ndarray, block: int, draws: int = 4000) -> tuple[float, float]:
    """95% interval for a mean when neighbouring values are related (forecasts overlap in time)."""
    rng = np.random.default_rng(20261224)
    n = len(difference)
    starts = rng.integers(0, n, size=(draws, int(np.ceil(n / block))))
    index = (starts[:, :, None] + np.arange(block)) % n
    means = difference[index.reshape(draws, -1)[:, :n]].mean(axis=1)
    return tuple(np.quantile(means, [0.025, 0.975]))


def summarise(tests: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for country, part in tests.groupby("country"):
        by_origin = part.groupby(["model", "origin"])["abs_error"].mean().unstack(0)
        base = by_origin["last value"]
        for name in MODELS:
            sub = part[part["model"] == name]
            row = {"country": country, "model": name, "origins": len(base), "mae": sub["abs_error"].mean(),
                   "mae_week_1": sub.loc[sub["horizon"] == 1, "abs_error"].mean(),
                   "mae_week_12": sub.loc[sub["horizon"] == HORIZON, "abs_error"].mean(),
                   "mean_pct_error": sub["pct_error"].mean(), "coverage_80": sub["in80"].mean(),
                   "coverage_95": sub["in95"].mean(),
                   "coverage_80_week_12": sub.loc[sub["horizon"] == HORIZON, "in80"].mean(),
                   "coverage_95_week_12": sub.loc[sub["horizon"] == HORIZON, "in95"].mean(),
                   "error_vs_baseline": sub["abs_error"].mean() / base.mean() - 1}
            recent = by_origin.index >= by_origin.index.max() - pd.Timedelta(weeks=52)
            row["error_vs_baseline_last_year"] = by_origin.loc[recent, name].mean() / base[recent].mean() - 1
            if name != "last value":
                low, high = block_bootstrap((by_origin[name] - base).to_numpy(), HORIZON // STEP * 2)
                # At least 5% lower error, a bootstrap interval below zero, and not worse in the last 52 weeks.
                row |= {"difference_low": low, "difference_high": high,
                        "beats_baseline": bool(row["error_vs_baseline"] <= -0.05 and high < 0
                                               and row["error_vs_baseline_last_year"] <= 0)}
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    con = connect()
    data = con.execute("""SELECT country_code, week_start, index_value FROM clean.demand_week
                          WHERE sector = 'Data & Analytics' ORDER BY 1, 2""").df()
    series = {c: (g["week_start"].to_numpy(), g["index_value"].to_numpy()) for c, g in data.groupby("country_code")}
    with ProcessPoolExecutor(max_workers=4) as pool:
        tests = pd.concat(pool.map(backtest_country, [(c, w, v) for c, (w, v) in series.items()]), ignore_index=True)
    summary = save(summarise(tests), "forecast_backtest")
    by_horizon = tests.groupby(["country", "model", "horizon"]).agg(
        mae=("abs_error", "mean"), coverage_80=("in80", "mean"), coverage_95=("in95", "mean")).reset_index()
    save(by_horizon, "forecast_error_by_week")

    forecasts, trends = [], []
    for country, (weeks, values) in series.items():
        winners = summary[(summary["country"] == country) & (summary["beats_baseline"] == True)]  # noqa: E712
        name = winners.sort_values("mae")["model"].iloc[0] if len(winners) else "last value"
        log_index = np.log(values)
        path, half80, half95 = predict(name, log_index), baseline_spread(log_index, .80), baseline_spread(log_index, .95)
        for h in range(HORIZON):
            forecasts.append({"country": country, "model": name, "week_start": pd.Timestamp(weeks[-1]) + pd.Timedelta(weeks=h + 1),
                              "horizon": h + 1, "forecast": np.exp(path[h]),
                              "low80": np.exp(path[h] - half80[h]), "high80": np.exp(path[h] + half80[h]),
                              "low95": np.exp(path[h] - half95[h]), "high95": np.exp(path[h] + half95[h])})
        # A single week can jump, so the published change uses four-week averages; the others are for comparison.
        change = {name: values[-k:].mean() / values[-52 - k:-52].mean() - 1 for name, k in
                  (("change_52w", 4), ("change_52w_last_week", 1), ("change_52w_13_week_average", 13))}
        year = change["change_52w"]
        size = "clear" if abs(year) >= YEAR_CLEAR else "slight" if abs(year) >= YEAR_SLIGHT else "none"
        direction = "about the same" if size == "none" else ("slightly " if size == "slight" else "") + ("higher" if year > 0 else "lower")
        trends.append({"country": country, "last_week": weeks[-1], "index": values[-1], **change,
                       "direction_past_year": direction,
                       "peak": values.max(), "peak_week": weeks[values.argmax()], "published_model": name})
    save(pd.DataFrame(forecasts), "forecast")
    save(pd.DataFrame(trends), "demand_trend")
    weekly = con.execute("""SELECT country_code AS country, sector, week_start, round(index_value, 2) AS index_value
                            FROM clean.demand_week ORDER BY 2, 1, 3""").df()
    save(weekly, "demand_index_weekly")
    print(summary[["country", "model", "mae", "error_vs_baseline", "coverage_80", "coverage_95", "beats_baseline"]].round(3).to_string())


if __name__ == "__main__":
    main()
