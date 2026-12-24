"""Five headline numbers calculated a second time from the raw files with plain pandas and numpy.

Nothing is imported from the SQL files or the models, so a mistake there would show up here.
The hand-written lists in mapping/ are shared.
"""
import re

import numpy as np
import pandas as pd
import pytest

from skillpay.paths import MAPPING, RAW, SNAPSHOTS
from skillpay.results import read

pytestmark = pytest.mark.skipif(not (RAW / "data_jobs.csv").exists(), reason="raw files not downloaded")

RENAMED_2026 = {"Role": "DevType", "Education": "EdLevel", "WorkSetting": "RemoteWork", "LanguagesHaveWorkedWith": "LanguageHaveWorkedWith",
                "DatabasesHaveWorkedWith": "DatabaseHaveWorkedWith", "CloudPlatHaveWorkedWith": "PlatformHaveWorkedWith"}
TOOLS = ["LanguageHaveWorkedWith", "DatabaseHaveWorkedWith", "PlatformHaveWorkedWith", "ToolsTechHaveWorkedWith"]
COLUMNS = {"ConvertedCompYearly", "Country", "DevType", "Employment", "WorkExp", "YearsCodePro", "EdLevel", "OrgSize", "RemoteWork",
           "MiscTechHaveWorkedWith", *TOOLS, *RENAMED_2026}


def regression(y, x, clusters=None):
    """Coefficients and robust standard errors: HC3, or clustered when clusters are given."""
    names, x, y = list(x), x.to_numpy(float), np.asarray(y, float)
    inverse = np.linalg.pinv(x.T @ x)
    beta = inverse @ x.T @ y
    error = y - x @ beta
    if clusters is None:
        leverage = ((x @ inverse) * x).sum(axis=1)
        rows, factor = x * (error / np.clip(1 - leverage, 1e-6, None))[:, None], 1.0
    else:
        rows = pd.DataFrame(x * error[:, None]).groupby(pd.factorize(clusters)[0]).sum().to_numpy()
        (n, k), g = x.shape, len(rows)
        factor = g / (g - 1) * (n - 1) / (n - k)
    se = np.sqrt(np.diag(inverse @ (rows.T @ rows) @ inverse) * factor)
    return pd.DataFrame({"b": beta, "se": se}, index=names)


def as_gap(row):
    return [np.exp(row["b"] + z * row["se"]) - 1 for z in (0, -1.96, 1.96)]


@pytest.fixture(scope="module")
def people():
    frames = []
    for year in (2023, 2024, 2025, 2026):
        frame = pd.read_csv(RAW / f"survey_{year}.csv", usecols=lambda c: c in COLUMNS, dtype=str, keep_default_na=False, na_values=["NA", ""])
        frames.append(frame.rename(columns=RENAMED_2026).assign(year=year))
    p = pd.concat(frames, ignore_index=True)
    prices = pd.read_csv(SNAPSHOTS / "worldbank_cpi_monthly.csv").query("country_code == 'USA'").set_index("period")["value"]
    p["pay"] = pd.to_numeric(p["ConvertedCompYearly"])
    works = p["Employment"].fillna("").str.contains("Employed|self-employed")
    p = p[works & p["pay"].between(1000, 1_000_000) & p["Country"].notna()].copy()
    p["pay"] *= p["year"].map({y: prices["2026M06"] / prices[f"{y}M06"] for y in (2023, 2024, 2025, 2026)})
    named = set(pd.read_csv(MAPPING / "countries.csv", keep_default_na=False)["survey_name"])
    p["country"] = p["Country"].where(p["Country"].isin(named), "Other")
    near_median = (p["pay"] / p.groupby("country")["pay"].transform("median")).between(1 / 8, 8)
    total = pd.to_numeric(p["WorkExp"], errors="coerce")
    coding = pd.to_numeric(p["YearsCodePro"].replace({"Less than 1 year": "0", "More than 50 years": "51"}), errors="coerce")
    p["experience"] = total.where(total.between(0, 60)).fillna(coding)
    p = p[near_median & p["experience"].notna() & p[TOOLS].notna().any(axis=1)]
    roles = pd.read_csv(MAPPING / "survey_roles.csv").set_index(["survey_year", "option_text"])["role"]
    p["role"] = pd.Series(pd.MultiIndex.from_frame(p[["year", "DevType"]]).map(roles), index=p.index)
    return p[p["role"].notna()].copy()


@pytest.fixture(scope="module")
def used(people):
    """One set of skills per person, and the number of tools outside the studied skills."""
    options = pd.read_csv(MAPPING / "survey_skill_options.csv").dropna(subset=["option_text"])
    lookup = {(r.survey_year, r.option_text): r.skill_id for r in options.itertuples()}
    studied = read("survey_skill_gaps")
    lists = people[[*TOOLS, "MiscTechHaveWorkedWith"]].fillna("").agg(";".join, axis=1).str.split(";")
    tools = [{t.strip() for t in row if t.strip()} for row in lists]
    skills = [{lookup.get((y, t)) for t in ts} for y, ts in zip(people["year"], tools)]
    every_year = studied.loc[studied["n"] == studied["n"].max(), "skill_id"]
    table = pd.DataFrame({s: [float(s in have) for have in skills] for s in every_year}, index=people.index)
    table["others"] = [np.log1p(sum(lookup.get((y, t)) not in set(studied["skill_id"]) for t in ts)) for y, ts in zip(people["year"], tools)]
    return table


def test_sample_size_and_raw_gap(people, used):
    published = read("survey_skill_gaps").set_index("skill_id")
    assert len(people) == published.loc["aws", "n"]
    log_pay = np.log(people["pay"])
    for skill in ("aws", "snowflake"):
        raw = np.exp(log_pay[used[skill] == 1].mean() - log_pay[used[skill] == 0].mean()) - 1
        assert raw == pytest.approx(published.loc[skill, "raw_gap"], abs=1e-4)


def test_adjusted_gaps(people, used):
    """The controls are coded again by hand; the gap may differ in the third decimal, not more."""
    education = people["EdLevel"].fillna("").str.extract("^(Bachelor|Master|Professional|Some college|Associate|Secondary|Primary)")[0]
    controls = pd.DataFrame({
        "country": people["country"].where(people["country"].map(people["country"].value_counts()) >= 10, "Other"),
        "experience": pd.cut(people["experience"], [-1, .999, 2.999, 4.999, 6.999, 9.999, 14.999, 19.999, 29.999, 99]).astype(str),
        "education": education.replace(["Some college", "Associate", "Secondary", "Primary"], "lower").fillna("other"),
        "size": people["OrgSize"].fillna("none"), "place": people["RemoteWork"].fillna("none").str[:6], "role": people["role"],
        "year": people["year"].astype(str), "employee": people["Employment"].str.contains("Employed").astype(str),
        "own_business": people["Employment"].str.contains("self-employed").astype(str)})
    x = pd.concat([used.assign(const=1.0), pd.get_dummies(controls, drop_first=True, dtype=float)], axis=1)
    fit = regression(np.log(people["pay"]), x)
    published = read("survey_skill_gaps").set_index("skill_id")
    for skill in ("aws", "snowflake"):
        assert as_gap(fit.loc[skill]) == pytest.approx(published.loc[skill, ["gap", "low", "high"]].tolist(), abs=0.004)


def test_matched_groups(people, used):
    band = pd.cut(people["experience"], [-1, 4.99, 9.99, 99]).astype(str)
    frame = people[["country", "role", "year"]].assign(band=band, uses=used["aws"], log_pay=np.log(people["pay"]))
    frame = frame[frame["country"] != "Other"]
    groups = frame.groupby(["country", "role", "band", "year", "uses"])["log_pay"].agg(["mean", "size"]).unstack().dropna()
    n1, n0 = groups["size"][1.0], groups["size"][0.0]
    weight = n1 * n0 / (n1 + n0)
    gap = np.exp(((groups["mean"][1.0] - groups["mean"][0.0]) * weight).sum() / weight.sum()) - 1
    row = read("matched_gap").set_index("skill_id").loc["aws"]
    assert len(groups) == row["groups"] and gap == pytest.approx(row["gap"], abs=1e-4)


def test_job_ads():
    columns = ["job_title_short", "job_title", "job_location", "job_via", "job_schedule_type", "job_work_from_home", "job_posted_date",
               "job_country", "salary_year_avg", "salary_hour_avg", "company_name", "job_skills"]
    ads = pd.read_csv(RAW / "data_jobs.csv", dtype=str, usecols=columns)
    place = ads["job_location"].fillna("").str.rsplit(",").str[-1].str.replace(r"\(.*\)", "", regex=True).str.strip()
    misfiled = (ads["job_country"] == "Sudan") & ~place.str.lower().str.contains("sudan")
    assert misfiled.sum() == read("audit_ads_overview").set_index("item").loc["Filed under Sudan, moved to United States", "n"]
    ads.loc[misfiled, "job_country"] = "United States"
    ads["state"] = place.where(place.str.fullmatch("[A-Z]{2}") & (place != "UK"), "none")
    ads = ads[ads["job_title_short"].isin(pd.read_csv(MAPPING / "ad_roles.csv")["job_title_short"])]
    ads["no_pay"] = ads["salary_year_avg"].isna() & ads["salary_hour_avg"].isna()
    ads = ads.sort_values(["no_pay", "job_posted_date"], kind="stable")
    ads = ads.drop_duplicates(["company_name", "job_title", "job_location", "job_country", "job_skills"]).dropna(subset=["job_skills"])
    tokens = ads["job_skills"].map(lambda text: set(re.findall("'([^']+)'", text)))
    guide = read("decision_guide").set_index("skill_id")
    assert np.mean([bool(t & {"sql", "t-sql"}) for t in tokens]) == pytest.approx(guide.loc["sql", "demand_share"], abs=1e-4)

    pay = pd.to_numeric(ads["salary_year_avg"])
    keep = (ads["job_country"] == "United States") & pay.between(15_000, 1_000_000) & ~ads["job_via"].fillna("").str.lower().str.contains("ai-jobs.net", regex=False)
    ads, tokens, pay = ads[keep], tokens[keep], pay[keep]
    published = read("ad_skill_gaps").set_index("skill_id")
    assert len(ads) == published.loc["aws", "n"]
    names = pd.read_csv(MAPPING / "ad_skill_tokens.csv")
    names = names[names["skill_id"].isin(published.index)]
    x = pd.DataFrame({s: [float(bool(t & set(g["token"]))) for t in tokens] for s, g in names.groupby("skill_id")}, index=ads.index)
    x["others"], x["const"] = [np.log1p(len(t - set(names["token"]))) for t in tokens], 1.0
    title = ads["job_title"].fillna("").str.lower()
    for flag, words in (("senior", "senior|sr|snr"), ("lead", "lead|principal|staff|head|director|manager|vp|chief"),
                        ("junior", "junior|jr|entry|intern|internship|trainee|graduate|associate")):
        x[flag] = title.str.contains(rf"\b(?:{words})\b").astype(float)
    x["remote"] = (ads["job_work_from_home"] == "True").astype(float)
    x["full_time"] = ads["job_schedule_type"].fillna("").str.contains("Full-time").astype(float)
    state = ads["state"].where(ads["state"].map(ads["state"].value_counts()) >= 30, "small")
    groups = pd.DataFrame({"title": ads["job_title_short"], "month": ads["job_posted_date"].str[:7], "state": state})
    x = pd.concat([x, pd.get_dummies(groups, drop_first=True, dtype=float)], axis=1)
    fit = regression(np.log(pay), x, ads["company_name"].fillna(pd.Series(ads.index.astype(str), ads.index)))
    for skill in ("aws", "spark", "snowflake"):
        assert as_gap(fit.loc[skill]) == pytest.approx(published.loc[skill, ["gap", "low", "high"]].tolist(), abs=0.002)
