"""Pay levels, adjusted skill gaps, gaps by country and role, job ads and robustness checks."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
import statsmodels.api as sm

from .build import connect
from .config import MIN_COUNTRY, MIN_ROLE_CELL, MIN_USERS, Z95
from .frames import ads_frame, pool_small, selected_skills, skill_blocks, survey_frame
from .paths import RESULTS
from .stats import PooledSlopes, design, holm, ols, percent, tidy

CONTROLS = ["country_fe", "survey_year", "experience_band", "role_fe", "education", "company_size",
            "work_setting", "employment_type"]
AD_CONTROLS = ["job_title_short", "month", "state", "full_time"]
AD_FLAGS = ["remote", "title_senior", "title_lead", "title_junior", "log_other_tools"]


def save(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    if np.isinf(frame.select_dtypes("number").to_numpy(float)).any():
        raise ValueError(f"{name} contains an infinite value")
    RESULTS.mkdir(exist_ok=True)
    frame.to_csv(RESULTS / f"{name}.csv", index=False, float_format="%.5g", lineterminator="\n")
    return frame


def median_interval(values: np.ndarray) -> tuple[float, float]:
    """95% interval for a median from order statistics (binomial method, no distribution assumed)."""
    from scipy.stats import binom
    values, n = np.sort(values), len(values)
    k = int(binom.ppf(0.025, n, 0.5))
    return values[max(k - 1, 0)], values[min(n - k, n - 1)]


def pay_levels(everyone: pd.DataFrame) -> pd.DataFrame:
    """Medians for employees. Self-employed people are left out: their income is not a salary."""
    rows = []
    groups = [("all", "all")] + [("all", r) for r in ("analyst", "scientist", "engineer")]
    countries = [c for c in everyone["country"].value_counts().index if c != "Other countries"]
    groups += [(c, r) for c in countries for r in ("all", "analyst", "scientist", "engineer")]
    for country, role in groups:
        for exp in ("all", "0-4", "5-9", "10+"):
            part = everyone
            if country != "all":
                part = part[part["country"] == country]
            if role != "all":
                part = part[part["data_role"] == role]
            if exp != "all":
                part = part[part["experience_group"] == exp]
            n_all, part = len(part), part[part["employment_type"] == "employee"]
            row = {"country": country, "role": role, "experience": exp, "n": len(part), "n_all": n_all}
            if len(part) >= MIN_ROLE_CELL:
                for unit, column in (("usd", "pay_usd_2026"), ("ppp", "pay_ppp_2026")):
                    values = part[column].dropna().to_numpy()
                    if len(values) < MIN_ROLE_CELL:
                        continue
                    low, high = median_interval(values)
                    row |= {f"median_{unit}": np.median(values), f"low_{unit}": low, f"high_{unit}": high,
                            f"p25_{unit}": np.quantile(values, .25), f"p75_{unit}": np.quantile(values, .75)}
            rows.append(row)
    return pd.DataFrame(rows)


# Survey: adjusted skill gaps

def survey_gaps(frame: pd.DataFrame, blocks, breadth: bool = True, controls=CONTROLS,
                together: bool = True) -> pd.DataFrame:
    """Adjusted gaps. Skills are modelled jointly, using the years in which each was asked."""
    results = []
    for years, available, reported in blocks:
        part = frame[frame["survey_year"].isin(years)]
        if len(part) < 100 or part["survey_year"].nunique() == 0:
            continue
        usable = [s for s in available if part[s].notna().all()]
        # Very small category levels break the robust standard errors, so they are merged.
        part = part.assign(**{c: pool_small(part[c].astype(str), 5, "small groups") for c in controls})
        extra = ["log_other_tools"] if breadth else []
        active = [c for c in controls if part[c].nunique() > 1]
        if together:
            table = tidy(ols(part, usable + extra, active), [s for s in reported if s in usable])
        else:
            table = pd.concat([tidy(ols(part, [s], active), [s]) for s in reported if s in usable])
        table["users"] = [int(part[s].sum()) for s in table["skill_id"]]
        table["n"] = len(part)
        results.append(table)
    out = pd.concat(results, ignore_index=True)
    out["p_holm"] = holm(out["p"])
    return out


def top_skill_differences(frame: pd.DataFrame, blocks, pairs) -> pd.DataFrame:
    """Difference between two adjusted gaps in the same model."""
    rows = []
    for first, second in pairs:
        years, available, _ = next(b for b in blocks if first in b[1] and second in b[1])
        part = frame[frame["survey_year"].isin(years)]
        fit = ols(part, available + ["log_other_tools"], CONTROLS)
        cov = fit.cov_params()
        gap = fit.params[first] - fit.params[second]
        se = np.sqrt(cov.loc[first, first] + cov.loc[second, second] - 2 * cov.loc[first, second])
        rows.append({"first": first, "second": second, "years": f"{years[0]}-{years[-1]}", "n": len(part),
                     "difference": percent(gap), "low": percent(gap - Z95 * se), "high": percent(gap + Z95 * se)})
    return pd.DataFrame(rows)


def raw_gaps(frame: pd.DataFrame, blocks) -> pd.DataFrame:
    tables = []
    for years, _, reported in blocks:
        part = frame[frame["survey_year"].isin(years)]
        tables += [tidy(ols(part, [s], []), [s]) for s in reported]
    return pd.concat(tables, ignore_index=True)


def gap_ladder(frame: pd.DataFrame, blocks) -> pd.DataFrame:
    """How each group of controls changes the gaps, from raw to fully adjusted."""
    steps = {
        "1 raw": raw_gaps(frame, blocks),
        "2 + country and year": survey_gaps(frame, blocks, False, ["country_fe", "survey_year"], together=False),
        "3 + experience, role and job": survey_gaps(frame, blocks, False, CONTROLS, together=False),
        "4 + other studied skills": survey_gaps(frame, blocks, False),
        "5 + number of other tools": survey_gaps(frame, blocks, True),
    }
    return pd.concat([t.assign(step=k) for k, t in steps.items()])[["step", "skill_id", "gap", "low", "high"]]


def hidden_factor(frame: pd.DataFrame, blocks, skills: list[str]) -> pd.DataFrame:
    """Robustness value of Cinelli and Hazlett (2020).

    The share of the remaining variation in both pay and skill use that a hidden factor would need
    to explain to bring the gap to zero (rv_zero) or its 95% interval to zero (rv_interval). The
    same shares for observed controls are included for scale.
    """
    def residual_ss(y, x):
        return float(((y - x @ np.linalg.lstsq(x, y, rcond=None)[0]) ** 2).sum())

    def robustness_value(f):
        return 0.0 if f <= 0 else 0.5 * (np.sqrt(f ** 4 + 4 * f ** 2) - f ** 2)

    rows = []
    for skill in skills:
        years, available, _ = next(b for b in blocks if skill in b[2])
        part = frame[frame["survey_year"].isin(years)]
        others = [s for s in available if s != skill] + ["log_other_tools"]
        y, d = part["log_pay"].to_numpy(), part[skill].to_numpy(float)
        x = design(part, others, CONTROLS).to_numpy(float)
        full = np.column_stack([x, d])
        df = len(y) - np.linalg.matrix_rank(full)
        with_skill, without = residual_ss(y, full), residual_ss(y, x)
        f = np.sqrt((without - with_skill) / with_skill)
        row = {"skill_id": skill, "n": len(y), "rv_zero": robustness_value(f), "rv_interval": robustness_value(f - Z95 / np.sqrt(df))}
        skill_ss = residual_ss(d, x)
        for name in ("experience_band", "role_fe", "company_size", "education"):
            less = design(part, others, [c for c in CONTROLS if c != name]).to_numpy(float)
            row[f"{name}_with_pay"] = 1 - with_skill / residual_ss(y, np.column_stack([less, d]))
            row[f"{name}_with_skill"] = 1 - skill_ss / residual_ss(d, less)
        rows.append(row)
    return pd.DataFrame(rows)


# Survey: gaps by country, role and experience

def pooled_gaps(frame: pd.DataFrame, blocks, countries: list[str], group_role: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Skill gaps for every country, role and experience group that has enough people."""
    rows, spreads = [], []
    for years, available, reported in blocks:
        part = frame[frame["survey_year"].isin(years)]
        model = PooledSlopes(part, available, ["country_fe", group_role, "experience_group"], ["log_other_tools"], CONTROLS)
        spreads.append({"years": f"{years[0]}-{years[-1]}", "n": len(part), "between_countries": model.tau["country_fe"],
                        "between_roles": model.tau[group_role], "between_experience_groups": model.tau["experience_group"]})
        data = part[part["is_data_role"]]

        def enough_in(group: pd.DataFrame, skill: str) -> bool:
            return min(group[skill].sum(), len(group) - group[skill].sum()) >= MIN_USERS

        block_rows, requests = [], []
        for country in ["all"] + countries:
            in_country = data if country == "all" else data[data["country"] == country]
            for role in ("all", "analyst", "scientist", "engineer"):
                in_role = data if role == "all" else data[data["data_role"] == role]
                for exp in ("all", "0-4", "5-9", "10+"):
                    in_exp = data if exp == "all" else data[data["experience_group"] == exp]
                    cell = in_country[in_country.index.isin(in_role.index) & in_country.index.isin(in_exp.index)]
                    levels = {k: v for k, v in (("country_fe", country), (group_role, role), ("experience_group", exp)) if v != "all"}
                    for skill in reported:
                        block_rows.append({
                            "skill_id": skill, "country": country, "role": role, "experience": exp,
                            "users": int(cell[skill].sum()), "n": len(cell),
                            "country_users": int(in_country[skill].sum()), "country_n": len(in_country),
                            "enough": all(enough_in(g, skill) for g in (in_country, in_role, in_exp))})
                        requests.append((skill, levels))
        log_gap, se = model.combinations(requests)
        table = pd.DataFrame(block_rows).assign(gap=percent(log_gap), low=percent(log_gap - Z95 * se),
                                                high=percent(log_gap + Z95 * se), log_gap=log_gap, se=se)
        table.loc[~table["enough"], ["gap", "low", "high", "log_gap", "se"]] = np.nan
        rows.append(table)
    return pd.concat(rows, ignore_index=True), pd.DataFrame(spreads)


def single_country_gaps(frame: pd.DataFrame, blocks, countries: list[str]) -> pd.DataFrame:
    """The same model fitted inside one country at a time, with no information shared between countries."""
    tables = []
    for country in countries:
        table = survey_gaps(frame[frame["country"] == country], blocks)
        table["country"] = country
        # each block has its own sample size, so the non-users come from n of that block
        tables.append(table[(table["users"] >= MIN_USERS) & (table["n"] - table["users"] >= MIN_USERS)])
    out = pd.concat(tables, ignore_index=True)
    out["p_holm_countries"] = out.groupby("skill_id")["p"].transform(holm)      # one test per country
    return out[["country", "skill_id", "gap", "low", "high", "p", "p_holm_countries", "users", "n"]]


def single_role_gaps(frame: pd.DataFrame, blocks) -> pd.DataFrame:
    """The survey model fitted inside one role at a time, without information from the other roles."""
    tables = []
    for role in ("analyst", "scientist", "engineer"):
        table = survey_gaps(frame[frame["data_role"] == role], blocks).assign(role=role)
        tables.append(table[(table["users"] >= MIN_USERS) & (table["n"] - table["users"] >= MIN_USERS)])
    return pd.concat(tables, ignore_index=True)[["role", "skill_id", "gap", "low", "high", "p_holm", "users", "n"]]


def data_role_interaction(everyone: pd.DataFrame, blocks) -> pd.DataFrame:
    """Skill gaps for data roles against all other professional roles."""
    tables = []
    for years, available, reported in blocks:
        part = everyone[everyone["survey_year"].isin(years)].copy()
        extra = []
        for skill in available:
            part[f"{skill}:data"] = part[skill] * part["is_data_role"]
            extra.append(f"{skill}:data")
        fit = ols(part, available + extra + ["log_other_tools"], CONTROLS)
        main = tidy(fit, reported)[["skill_id", "gap", "low", "high"]].add_prefix("others_").rename(columns={"others_skill_id": "skill_id"})
        difference = tidy(fit, [f"{s}:data" for s in reported])
        difference["skill_id"] = reported
        total = fit.params[reported].to_numpy() + fit.params[[f"{s}:data" for s in reported]].to_numpy()
        table = main.merge(difference[["skill_id", "gap", "low", "high", "p"]].rename(
            columns={"gap": "difference", "low": "difference_low", "high": "difference_high", "p": "difference_p"}))
        table["data_roles_gap"] = percent(total)
        table["n_all"], table["n_data"] = len(part), int(part["is_data_role"].sum())
        tables.append(table)
    out = pd.concat(tables, ignore_index=True)
    out["difference_p_holm"] = holm(out["difference_p"])
    return out


# Job ads

def ad_gaps(frame: pd.DataFrame, skills: list[str], place: str = "state") -> pd.DataFrame:
    controls = [c for c in AD_CONTROLS if c != "state"] + [place]
    table = tidy(ols(frame, skills + AD_FLAGS, controls, cluster="company"), skills)
    table["users"] = [int(frame[s].sum()) for s in skills]
    table["n"] = len(frame)
    table["p_holm"] = holm(table["p"])
    return table


def ad_gaps_within_company(frame: pd.DataFrame, skills: list[str]) -> pd.DataFrame:
    """Compare ads of the same company only: every variable is taken as a difference from the company's average."""
    frame = frame[frame.groupby("company")["ad_id"].transform("size") > 1].reset_index(drop=True)
    x = design(frame, skills + AD_FLAGS, AD_CONTROLS).drop(columns="const")
    x = x.loc[:, x.std() > 0]
    group = pd.factorize(frame["company"])[0]
    demean = lambda v: v - v.groupby(group).transform("mean")  # noqa: E731
    fit = sm.OLS(demean(frame["log_pay"]), demean(x)).fit(cov_type="cluster", cov_kwds={"groups": group})
    return tidy(fit, skills).assign(users=[int(frame[s].sum()) for s in skills], n=len(frame))


def compare_sources(survey: pd.DataFrame, survey_us: pd.DataFrame, ads: pd.DataFrame, skills: pd.DataFrame) -> pd.DataFrame:
    keep = ["skill_id", "gap", "low", "high", "users", "n", "p_holm"]
    out = skills[["skill_id", "label", "skill_group", "in_survey", "survey_share", "ad_share"]]
    out = out.merge(survey[keep].add_prefix("survey_").rename(columns={"survey_skill_id": "skill_id"}), how="left")
    out = out.merge(survey_us[keep[:-1]].add_prefix("survey_us_").rename(columns={"survey_us_skill_id": "skill_id"}), how="left")
    out = out.merge(ads[keep].add_prefix("ads_").rename(columns={"ads_skill_id": "skill_id"}), how="left")

    def verdict(r):
        if not r["in_survey"]:
            return "ads only"
        clear_s, clear_a = r["survey_low"] * r["survey_high"] > 0, r["ads_low"] * r["ads_high"] > 0
        same = r["survey_gap"] * r["ads_gap"] > 0
        if clear_s and clear_a:
            return ("confirmed higher" if r["survey_gap"] > 0 else "confirmed lower") if same else "sources disagree"
        return "one source only" if clear_s or clear_a else "no clear gap in either"
    out["verdict"] = out.apply(verdict, axis=1)
    return out


def robustness(con, frame: pd.DataFrame, blocks) -> pd.DataFrame:
    wide = survey_frame(con, "clean.respondent_wide")
    limits = wide["log_pay"].quantile([0.01, 0.99])
    winsorised = wide.assign(log_pay=wide["log_pay"].clip(*limits))
    options = wide["tools_listed"] <= 60
    extra = con.execute("SELECT * FROM clean.respondent_industry").df()
    with_industry = frame.merge(extra, on="respondent_id")
    with_industry["people_manager"] = with_industry["people_manager"].map({True: "yes", False: "no"})
    variants = {
        "Main result": (frame, {}),
        "Outliers: only 1,000 to 1,000,000 USD": (wide, {}),
        "Outliers: pay within a factor of 4 of the country median": (frame[frame["pay_to_country_median"].between(1 / 4, 4)], {}),
        "Outliers: extreme 1% capped instead of removed": (winsorised, {}),
        "Latest year only (2026)": (frame[frame["survey_year"] == 2026], {}),
        "2023 only": (frame[frame["survey_year"] == 2023], {}),
        "2024 only": (frame[frame["survey_year"] == 2024], {}),
        "2025 only": (frame[frame["survey_year"] == 2025], {}),
        "Latest two years (2025-2026)": (frame[frame["survey_year"] >= 2025], {}),
        "United States excluded": (frame[frame["country"] != "United States"], {}),
        "Full-time employees only": (frame[frame["full_time_employee"]], {}),
        "Without the control for number of other tools": (frame, {"breadth": False}),
        "Without controls for role; company size and work setting": (
            frame, {"controls": [c for c in CONTROLS if c not in ("role_fe", "company_size", "work_setting")]}),
        "Without AI/ML engineers (2025-2026)": (frame[frame["role_raw"] != "AI/ML engineer"], {}),
        "Without people listing more than 60 tools": (wide[options & wide["pay_to_country_median"].between(1 / 8, 8)], {}),
        "Only people who stated industry and manager role": (with_industry, {}),
        "Same people, with industry and manager controls": (with_industry, {"controls": CONTROLS + ["industry_group", "people_manager"]}),
    }
    tables = []
    for name, (data, kwargs) in variants.items():
        present = set(data["survey_year"].unique())
        usable = []
        for years, available, reported in blocks:
            kept = tuple(y for y in years if y in present)
            if kept:
                usable.append((kept, available, reported))
        tables.append(survey_gaps(data, usable, **kwargs).assign(variant=name))
    return pd.concat(tables, ignore_index=True)


def main() -> None:
    con = connect()
    skills, blocks = selected_skills(con), skill_blocks(con)
    data, everyone = survey_frame(con), survey_frame(con, data_roles_only=False)
    start = time.time()

    def note(text):
        print(f"{text:46s} {time.time() - start:5.0f}s", flush=True)

    save(pay_levels(data), "pay_levels")
    adjusted = survey_gaps(data, blocks)
    raw = raw_gaps(data, blocks)
    medians = con.execute("SELECT * FROM out.raw_gap").df()
    survey = adjusted.merge(raw[["skill_id", "gap", "low", "high"]].add_prefix("raw_").rename(columns={"raw_skill_id": "skill_id"}))
    survey = survey.merge(medians[["skill_id", "non_users", "median_users", "median_non_users"]]).merge(skills[["skill_id", "label"]])
    save(survey, "survey_skill_gaps")
    save(gap_ladder(data, blocks), "gap_ladder")
    save(top_skill_differences(data, blocks, [("aws", "snowflake"), ("aws", "spark"), ("spark", "snowflake"), ("aws", "bigquery")]),
         "top_skill_differences")
    save(hidden_factor(data, blocks, ["aws", "spark", "snowflake", "bigquery", "kubernetes"]), "hidden_factor")
    note("Adjusted survey gaps")

    counts = data["country"].value_counts()
    countries = [c for c in counts[counts >= MIN_COUNTRY].index if c != "Other countries"]
    data["role_group"] = data["data_role"]
    by_group, spread = pooled_gaps(data, blocks, countries, "role_group")
    save(by_group, "skill_gaps_by_group")
    save(spread, "between_group_spread")
    save(single_country_gaps(data, blocks, countries), "skill_gaps_single_country")
    save(single_role_gaps(data, blocks), "skill_gaps_single_role")
    note("Pooled gaps, data roles")
    save(data_role_interaction(everyone, blocks), "data_role_interaction")
    note("All professionals with data-role interaction")

    ads = ads_frame(con)
    ad_skills = list(skills["skill_id"])
    ad_table = ad_gaps(ads, ad_skills)
    ad_raw = pd.concat([tidy(ols(ads, [s], [], cluster="company"), [s]) for s in ad_skills])
    save(ad_table.merge(ad_raw[["skill_id", "gap", "low", "high"]].add_prefix("raw_").rename(columns={"raw_skill_id": "skill_id"})), "ad_skill_gaps")
    survey_us = survey_gaps(data[data["country"] == "United States"], blocks)
    save(compare_sources(adjusted, survey_us, ad_table, skills), "source_comparison")
    more = pd.concat([
        ad_table.assign(variant="Main: US, yearly pay, employer figure"),
        ad_gaps(ads_frame(con, hourly=True), ad_skills).assign(variant="US; hourly pay added at 2080 hours a year"),
        ad_gaps_within_company(ads, ad_skills).assign(variant="US; ads compared within the same company"),
        *(ad_gaps(ads[ads["role"] == role], ad_skills).assign(variant=f"US; {role} ads only") for role in ("analyst", "scientist", "engineer")),
        ad_gaps(ads_frame(con, us_only=False), ad_skills, "country_fe").assign(variant="All countries, country control"),
    ])
    save(more[["variant", "skill_id", "gap", "low", "high", "users", "n"]], "ad_gap_variants")
    note("Job ads")
    save(robustness(con, data, blocks), "robustness")
    note("Robustness")


if __name__ == "__main__":
    main()
