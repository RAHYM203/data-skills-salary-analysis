"""Statistics checked on simulated data with known answers."""
import numpy as np
import pandas as pd
import pytest
from statsmodels.stats.multitest import multipletests

from skillpay.config import MIN_COUNTRY, MIN_ROLE_CELL, MIN_USERS
from skillpay.forecast import HORIZON, MODELS, baseline_spread, block_bootstrap, predict, published_model, summarise
from skillpay.models import median_interval
from skillpay.paths import RESULTS
from skillpay.stats import PooledSlopes, holm, median_regression, ols, tidy


@pytest.fixture(scope="module")
def simulated():
    """4,000 people; true gap of skill a is 0.10 in every country, skill b has no gap."""
    rng = np.random.default_rng(7)
    n = 4000
    country = rng.choice(["big", "middle", "small"], n, p=[0.7, 0.28, 0.02])
    a = rng.random(n) < np.where(country == "big", 0.6, 0.2)       # skill a is common in the high-paying country
    b = rng.random(n) < 0.4
    log_pay = 11 + 0.5 * (country == "big") + 0.10 * a + rng.normal(0, 0.4, n)
    return pd.DataFrame({"log_pay": log_pay, "a": a.astype(float), "b": b.astype(float), "country": country, "role": "x"})


def test_adjustment_removes_the_country_effect(simulated):
    raw = tidy(ols(simulated, ["a"], []), ["a"]).iloc[0]
    adjusted = tidy(ols(simulated, ["a", "b"], ["country"]), ["a", "b"]).set_index("skill_id")
    assert raw["log_gap"] > 0.2
    assert abs(adjusted.loc["a", "log_gap"] - 0.10) < 3 * adjusted.loc["a", "se"]
    assert adjusted.loc["b", "low"] < 0 < adjusted.loc["b", "high"]


def test_pooling_pulls_small_groups_towards_the_overall_gap(simulated):
    model = PooledSlopes(simulated, ["a", "b"], ["country"], [], ["country"])
    (overall, small), (se_all, se_small) = model.combinations([("a", {}), ("a", {"country": "small"})])
    alone = ols(simulated[simulated["country"] == "small"], ["a", "b"], []).params["a"]
    assert overall == pytest.approx(0.10, abs=0.03)
    assert abs(small - overall) < abs(alone - overall)
    assert se_small > se_all


def test_pooling_uses_the_noise_of_each_group():
    """Two equal-sized groups with different gaps: the overall gap leans to the one with less noise."""
    rng = np.random.default_rng(3)
    n = 3000
    frame = pd.DataFrame({"country": np.repeat(["quiet", "noisy"], n), "a": rng.integers(0, 2, 2 * n).astype(float)})
    noise = np.where(frame["country"] == "quiet", 0.2, 0.8)
    frame["log_pay"] = 10 + 0.05 * frame["a"] + rng.normal(0, noise)
    (gap,), (se,) = PooledSlopes(frame, ["a"], ["country"], [], ["country"], noise=noise).combinations([("a", {"country": "quiet"})])
    _, (equal_se,) = PooledSlopes(frame, ["a"], ["country"], [], ["country"]).combinations([("a", {"country": "quiet"})])
    assert abs(gap - 0.05) < 3 * se
    assert se < 0.7 * equal_se


def test_weights_and_median_regression(simulated):
    twice = pd.concat([simulated, simulated[simulated["country"] == "big"]])
    weighted = ols(simulated.assign(w=np.where(simulated["country"] == "big", 2.0, 1.0)), ["a"], ["country"], weights="w")
    assert weighted.params["a"] == pytest.approx(ols(twice, ["a"], ["country"]).params["a"])
    outlier = simulated.copy()
    outlier.loc[outlier.index[outlier["a"] == 1][:20], "log_pay"] += 10
    average, median = (fit(outlier, ["a"], ["country"]).params["a"] - fit(simulated, ["a"], ["country"]).params["a"]
                       for fit in (ols, median_regression))
    assert average > 0.08 and abs(median) < 0.02


def test_model_choice_and_test_use_different_periods():
    """A model that wins before 2025 and loses afterwards must not be published."""
    rows = []
    for origin in pd.date_range("2024-01-01", "2025-12-29", freq="14D"):
        for name in MODELS:
            error = 1.0 if name == "no change" else 0.5 if origin < pd.Timestamp("2025-01-01") and name == "recent trend" else 2.0
            rows += [{"country": "XX", "origin": origin, "model": name, "horizon": h, "abs_error": error, "in80": True, "in95": True} for h in (1, 12)]
    summary = summarise(pd.DataFrame(rows))
    assert summary.set_index("model").loc["recent trend", "chosen"]
    assert published_model(summary, "XX") == "no change"


def test_holm_matches_statsmodels():
    p = pd.Series([0.001, 0.04, 0.03, 0.2, 0.0004])
    assert np.allclose(holm(p), multipletests(p, method="holm")[1])


def test_median_interval_covers_the_true_median():
    rng = np.random.default_rng(1)
    hits = [low <= 1.0 <= high for low, high in (median_interval(np.exp(rng.normal(0, 1, 60))) for _ in range(1000))]
    assert 0.93 <= np.mean(hits) <= 0.99


def test_forecast_models():
    line = np.log(100) + 0.01 * np.arange(200)
    assert np.allclose(predict("no change", line), line[-1])
    assert np.allclose(predict("recent trend", line), line[-1] + 0.01 * np.arange(1, HORIZON + 1))
    assert np.allclose(baseline_spread(line, 0.95), 0.01 * np.arange(1, HORIZON + 1))
    low, high = block_bootstrap(np.full(60, -0.2), 12)
    assert low == pytest.approx(-0.2) and high == pytest.approx(-0.2)


def test_small_groups_are_never_published():
    pay = pd.read_csv(RESULTS / "pay_levels.csv")
    assert pay.loc[pay["n"] < MIN_ROLE_CELL, "median_usd"].isna().all()
    gaps = pd.read_csv(RESULTS / "skill_gaps_by_group.csv")
    shown = gaps[gaps["gap"].notna() & (gaps["country"] != "all")]
    assert (shown["country_users"] >= MIN_USERS).all()
    assert (shown["country_n"] - shown["country_users"] >= MIN_USERS).all()
    assert set(gaps["country"]) - {"all"} == set(pay[(pay["role"] == "all") & (pay["experience"] == "all") & (pay["n_all"] >= MIN_COUNTRY) & (pay["country"] != "all")]["country"])
