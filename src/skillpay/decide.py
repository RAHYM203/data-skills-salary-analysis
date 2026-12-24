"""Classify the skills, build the worked examples and export the SQL result tables."""
from __future__ import annotations

import json

import pandas as pd

from .build import connect
from .config import DEMAND_COMMON, DEMAND_USEFUL, GAP_LITTLE, GAP_WORTHWHILE, MIN_ROLE_CELL
from .paths import RESULTS
from .results import read, save

LEARN = "Best supported for higher pay"
SOME = "Supported in some countries or roles"
COMMON = "Common requirement, no large pay advantage"
RARE = "No large pay advantage, less often required"
UNSURE = "Not enough evidence"

EXAMPLES = [
    {"who": "Junior analyst in Poland", "country": "Poland", "role": "analyst", "experience": "0-4", "knows": ["excel", "sql"]},
    {"who": "Data engineer in Germany, 7 years", "country": "Germany", "role": "engineer", "experience": "5-9", "knows": ["python", "sql", "docker"]},
    {"who": "Senior data scientist in the United States", "country": "United States", "role": "scientist", "experience": "10+", "knows": ["python", "sql", "r", "pandas", "sklearn"]},
]


def export_sql_tables(con) -> None:
    for schema in ("audit", "out"):
        for (name,) in con.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = ? ORDER BY 1", [schema]).fetchall():
            save(con.execute(f"SELECT * FROM {schema}.{name} ORDER BY ALL").df(), f"audit_{name}" if schema == "audit" else name)
    save(con.execute("SELECT * FROM clean.skill_share ORDER BY mean_share DESC").df()
         .merge(con.execute("SELECT skill_id, rank FROM clean.skill_selected").df(), how="left"), "skill_selection")


def classify(sources: pd.DataFrame, cells: pd.DataFrame, demand: pd.DataFrame) -> pd.DataFrame:
    country_cells = cells[(cells["role"] == "all") & (cells["experience"] == "all") & (cells["country"] != "all") & cells["enough"]]
    share = demand[demand["role"] == "all"].set_index(["country", "skill_id"])["share"]
    rows = []
    for r in sources.itertuples():
        holds, tested = [], country_cells[country_cells["skill_id"] == r.skill_id]
        for c in tested.itertuples():
            if c.low > 0 and c.gap >= GAP_WORTHWHILE and share.get((c.country, c.skill_id), 0) >= DEMAND_USEFUL:
                holds.append(c.country)
        upper = [v for v in (r.survey_high, r.ads_high) if pd.notna(v)]
        worthwhile = pd.notna(r.survey_gap) and r.survey_gap >= GAP_WORTHWHILE and r.survey_low > 0
        if r.verdict == "confirmed higher" and worthwhile and r.survey_p_holm < 0.05 and r.ad_share >= DEMAND_USEFUL:
            label = LEARN
        elif r.verdict == "sources disagree":
            label = UNSURE
        elif worthwhile and holds:
            label = SOME
        elif max(upper) < GAP_LITTLE:
            label = COMMON if r.ad_share >= DEMAND_COMMON else RARE
        else:
            label = UNSURE
        strength = {"confirmed higher": "Two sources agree", "confirmed lower": "Two sources agree",
                    "ads only": "One source (US job ads)", "sources disagree": "Sources disagree"}.get(r.verdict, "")
        if not strength:
            strength = "Clear in one source only" if r.verdict == "one source only" else "No clear gap in either source"
        rows.append({"skill_id": r.skill_id, "label": r.label, "skill_group": r.skill_group, "decision": label, "evidence": strength,
                     "gap": r.survey_gap, "low": r.survey_low, "high": r.survey_high, "users": r.survey_users, "n": r.survey_n,
                     "ads_gap": r.ads_gap, "ads_low": r.ads_low, "ads_high": r.ads_high, "ads_n": r.ads_n, "ads_users": r.ads_users,
                     "demand_share": r.ad_share, "countries_tested": len(tested), "countries_where_it_holds": "; ".join(holds)})
    order = {LEARN: 0, SOME: 1, COMMON: 2, RARE: 3, UNSURE: 4}
    out = pd.DataFrame(rows)
    return out.assign(_o=out["decision"].map(order)).sort_values(["_o", "gap", "demand_share"], ascending=[True, False, False]).drop(columns="_o")


# The leading skills cannot be ranked on pay (results/top_skill_differences.csv), so demand sets the order.
def worked_examples(cells, demand, levels, decisions) -> list[dict]:
    labels = decisions.set_index("skill_id")
    out = []
    for e in EXAMPLES:
        cell = cells[(cells["country"] == e["country"]) & (cells["role"] == e["role"]) & (cells["experience"] == e["experience"])]
        need = demand[(demand["country"] == e["country"]) & (demand["role"] == e["role"])].set_index("skill_id")
        options = []
        for c in cell[cell["enough"] & ~cell["skill_id"].isin(e["knows"])].itertuples():
            options.append({"skill_id": c.skill_id, "label": labels.loc[c.skill_id, "label"], "gap": c.gap, "low": c.low, "high": c.high,
                            "users_country": int(c.country_users), "n_country": int(c.country_n), "users_cell": int(c.users), "n_cell": int(c.n),
                            "demand": float(need["share"].get(c.skill_id, float("nan"))), "decision": labels.loc[c.skill_id, "decision"]})
        paying = [o for o in options if o["low"] > 0 and o["gap"] >= GAP_WORTHWHILE and o["demand"] >= DEMAND_USEFUL
                  and o["decision"] in (LEARN, SOME)]
        requested = [{"skill_id": s, "label": labels.loc[s, "label"], "demand": float(v)}
                     for s, v in need["share"].sort_values(ascending=False).items() if s not in e["knows"]][:4]
        pay = None
        for role, exp in ((e["role"], e["experience"]), ("all", e["experience"]), (e["role"], "all"), ("all", "all")):
            row = levels[(levels["country"] == e["country"]) & (levels["role"] == role) & (levels["experience"] == exp)].iloc[0]
            if row["n"] >= MIN_ROLE_CELL:
                pay = {"role": role, "experience": exp, "n": int(row["n"]), "median": row["median_usd"], "low": row["low_usd"], "high": row["high_usd"]}
                break
        out.append({**e, "ads_in_country_role": int(need["ads"].iloc[0]), "pay": pay,
                    "paying": sorted(paying, key=lambda o: -o["demand"]), "requested": requested})
    return out


def gaps_in_dollars(cells: pd.DataFrame, sources: pd.DataFrame, levels: pd.DataFrame) -> pd.DataFrame:
    """What the gaps amount to on the median pay of US data employees."""
    everyone = (levels["role"] == "all") & (levels["experience"] == "all")
    median = levels.loc[everyone & (levels["country"] == "United States"), "median_usd"].iloc[0]
    usa = cells[(cells["country"] == "United States") & (cells["role"] == "all") & (cells["experience"] == "all")]
    out = usa.merge(sources[["skill_id", "label", "ads_gap"]])[["skill_id", "label", "gap", "ads_gap"]]
    out = out[out["skill_id"].isin(["aws", "spark", "snowflake"])].assign(us_median=median)
    return out.assign(survey_usd=out["gap"] * median, ads_usd=out["ads_gap"] * median)


def main() -> None:
    con = connect()
    export_sql_tables(con)
    cells, sources, demand, levels = read("skill_gaps_by_group"), read("source_comparison"), read("demand_by_skill"), read("pay_levels")
    decisions = save(classify(sources, cells, demand), "decision_guide")
    save(gaps_in_dollars(cells, sources, levels), "gaps_in_dollars")
    examples = worked_examples(cells, demand, levels, decisions)
    (RESULTS / "worked_examples.json").write_text(json.dumps(examples, indent=1), encoding="utf-8")

    # Skills that would agree by chance if clear results were spread over the skills independently in each source.
    shared = sources[sources["in_survey"]]
    both = len(shared)
    up_survey, down_survey = (shared["survey_low"] > 0).sum(), (shared["survey_high"] < 0).sum()
    up_ads, down_ads = (shared["ads_low"] > 0).sum(), (shared["ads_high"] < 0).sum()
    save(pd.DataFrame([{"skills_in_both_sources": both, "clear_in_survey": up_survey + down_survey, "clear_in_ads": up_ads + down_ads,
                        "expected_if_unrelated": (up_survey * up_ads + down_survey * down_ads) / both,
                        "confirmed": int(sources["verdict"].str.startswith("confirmed").sum())}]), "confirmation_rule")

    # Do survey country levels rank like the official earnings of "Professionals"?
    medians = levels[(levels["role"] == "all") & (levels["experience"] == "all") & levels["median_usd"].notna()]
    check = medians.merge(read("eurostat_professionals"), on="country")[["country", "n", "median_usd", "mean_annual_eur_2022"]]
    check["rank_correlation"] = check["median_usd"].corr(check["mean_annual_eur_2022"], method="spearman")
    check["countries"] = len(check)
    save(check, "eurostat_cross_check")
    print(decisions[["label", "decision", "evidence", "gap", "low", "high", "ads_gap", "demand_share", "countries_tested", "countries_where_it_holds"]].round(3).to_string())
    for e in examples:
        print(e["who"], e["pay"], [(o["label"], round(o["gap"], 3), round(o["low"], 3), round(o["high"], 3), round(o["demand"], 3), o["users_country"], o["n_country"], o["n_cell"]) for o in e["paying"]], e["requested"])
    print(check.to_string())


if __name__ == "__main__":
    main()
