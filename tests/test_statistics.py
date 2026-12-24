"""Statistics checked on simulated data with known answers."""
import numpy as np
import pandas as pd
import pytest
from statsmodels.stats.multitest import multipletests

from skillpay.config import MIN_COUNTRY, MIN_ROLE_CELL, MIN_USERS
from skillpay.forecast import HORIZON, baseline_spread, block_bootstrap, predict
from skillpay.models import median_interval
from skillpay.paths import RESULTS
from skillpay.stats import PooledSlopes, holm, ols, tidy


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


def test_holm_matches_statsmodels():
    p = pd.Series([0.001, 0.04, 0.03, 0.2, 0.0004])
    assert np.allclose(holm(p), multipletests(p, method="holm")[1])


def test_median_interval_covers_the_true_median():
    rng = np.random.default_rng(1)
    hits = [low <= 1.0 <= high for low, high in (median_interval(np.exp(rng.normal(0, 1, 60))) for _ in range(1000))]
    assert 0.93 <= np.mean(hits) <= 0.99


def test_forecast_models():
    line = np.log(100) + 0.01 * np.arange(200)
    assert np.allclose(predict("last value", line), line[-1])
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
