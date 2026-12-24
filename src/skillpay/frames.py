"""Load the clean tables as data frames for the models."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

from .config import MIN_COUNTRY_FE
from .stats import design


def selected_skills(con) -> pd.DataFrame:
    return con.execute("SELECT * FROM clean.skill_selected ORDER BY rank").df()


def survey_frame(con, table: str = "clean.respondent", data_roles_only: bool = True) -> pd.DataFrame:
    """One row per respondent; one 0/1 column per skill (missing if not asked that year)."""
    where = "WHERE is_data_role" if data_roles_only else ""
    base = con.execute(f"""
        SELECT r.*, b.other_tools FROM {table} r JOIN clean.worker_breadth b USING (respondent_id) {where}
        ORDER BY respondent_id""").df()
    used = con.execute(f"""
        SELECT s.respondent_id, s.skill_id FROM clean.worker_skill s JOIN {table} r USING (respondent_id)
        JOIN clean.skill_selected USING (skill_id) {where}""").df()
    wide = pd.crosstab(used["respondent_id"], used["skill_id"]).clip(upper=1)
    base = base.join(wide, on="respondent_id")
    asked = con.execute("SELECT skill_id, survey_year, asked FROM clean.skill_years JOIN clean.skill_selected USING (skill_id) WHERE in_survey").df()
    for skill, years in asked[asked["asked"]].groupby("skill_id")["survey_year"]:
        column = base[skill].fillna(0).astype(float)
        base[skill] = column.where(base["survey_year"].isin(set(years)))
    base["log_pay"] = np.log(base["pay_usd_2026"])
    base["log_other_tools"] = np.log1p(base["other_tools"])
    base["country_fe"] = pool_small(base["country"], MIN_COUNTRY_FE, "Other countries")
    base["role_fe"] = pool_small(base["data_role"].fillna(base["role_raw"]), 50, "Small roles")
    return base


def response_weights(con, skills: list[str]) -> pd.Series:
    """Weights that undo who tends to state pay: 1 / probability that a data worker gave usable pay.

    The probability comes from a logistic regression on everything else that is known about the person,
    including the skills. The largest 1% of weights are capped.
    """
    people = con.execute("""
        SELECT w.*, r.respondent_id IS NOT NULL AS usable
        FROM stg.worker w LEFT JOIN clean.respondent r USING (respondent_id)
        WHERE w.is_data_role AND w.answered_tools AND w.experience_years IS NOT NULL AND w.country IS NOT NULL
        ORDER BY respondent_id""").df()
    used = con.execute("SELECT s.* FROM clean.worker_skill s JOIN stg.worker w USING (respondent_id) WHERE w.is_data_role").df()
    people = people.join(pd.crosstab(used["respondent_id"], used["skill_id"])[skills], on="respondent_id").fillna({s: 0 for s in skills})
    people["country"] = pool_small(people["country"], 30, "Other countries")
    x = design(people, skills, ["country", "survey_year", "experience_band", "data_role", "education", "company_size",
                                "work_setting", "employment_type"])
    chance = sm.GLM(people["usable"].astype(float), x, family=sm.families.Binomial()).fit().fittedvalues
    weights = pd.Series((1 / chance).to_numpy(), index=people["respondent_id"])[people["usable"].to_numpy()]
    return weights.clip(upper=weights.quantile(0.99))


def pool_small(column: pd.Series, minimum: int, label: str) -> pd.Series:
    counts = column.value_counts()
    return column.where(column.map(counts) >= minimum, label)


def skill_blocks(con) -> list[tuple[tuple[int, ...], list[str], list[str]]]:
    """Group skills by the years they were asked.

    Returns (years, all skills asked in every one of these years, skills reported from this block).
    """
    asked = con.execute("""SELECT skill_id, list(survey_year ORDER BY survey_year) AS years FROM clean.skill_years
                           JOIN clean.skill_selected s USING (skill_id) WHERE asked GROUP BY skill_id, s.rank ORDER BY s.rank""").df()
    years_of = {r.skill_id: tuple(int(y) for y in r.years) for r in asked.itertuples()}
    blocks = []
    for years in sorted(set(years_of.values()), key=len, reverse=True):
        available = [s for s, ys in years_of.items() if set(years) <= set(ys)]
        blocks.append((years, available, [s for s, ys in years_of.items() if ys == years]))
    return blocks


def ads_frame(con, us_only: bool = True, hourly: bool = False) -> pd.DataFrame:
    """Ads with employer-stated yearly pay (and optionally hourly pay times 2,080 hours)."""
    pay = "coalesce(pay_year, pay_hour * 2080)" if hourly else "pay_year"
    place = "a.country = 'United States'" if us_only else "TRUE"
    base = con.execute(f"""
        SELECT a.*, {pay} AS pay, b.other_tools FROM clean.ad a JOIN clean.ad_breadth b USING (ad_id)
        WHERE {pay} BETWEEN 15000 AND 1000000 AND NOT estimated_pay_site AND has_skills AND {place}
        ORDER BY ad_id""").df()
    used = con.execute("SELECT s.ad_id, s.skill_id FROM clean.ad_skill s JOIN clean.skill_selected USING (skill_id)").df()
    used = used[used["ad_id"].isin(set(base["ad_id"]))]
    wide = pd.crosstab(used["ad_id"], used["skill_id"]).clip(upper=1).astype(float)
    base = base.join(wide, on="ad_id")
    skills = list(wide.columns)
    base[skills] = base[skills].fillna(0.0)
    base["log_pay"] = np.log(base["pay"])
    base["log_other_tools"] = np.log1p(base["other_tools"])
    base["month"] = base["posted_month"].astype(str)
    base["state"] = pool_small(base["us_state"].fillna("not stated"), 30, "small states")
    base["country_fe"] = pool_small(base["country"], 20, "Other countries")
    base["full_time"] = np.where(base["job_schedule_type"].fillna("").str.contains("Full-time"), "yes", "no")
    for flag in ("remote", "title_senior", "title_lead", "title_junior"):
        base[flag] = base[flag].fillna(False).astype(float)
    base["company"] = base["company_name"].fillna("unknown " + base["ad_id"].astype(str))
    return base
