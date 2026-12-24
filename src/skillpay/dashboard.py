"""Write docs/data.js, the dashboard's only data file, from results/."""
from __future__ import annotations

import json

import pandas as pd

from .config import DEMAND_CLOSE, DEMAND_COMMON, GAP_WORTHWHILE, MIN_COUNTRY, MIN_ROLE_CELL, MIN_USERS
from .paths import DOCS, MAPPING
from .results import read


def number(value, digits=6):
    return None if pd.isna(value) else round(float(value), digits)


def main() -> None:
    decisions, cells, demand = read("decision_guide"), read("skill_gaps_by_group"), read("demand_by_skill")
    levels, trend, forecast, weekly = read("pay_levels"), read("demand_trend"), read("forecast"), read("demand_index_weekly")
    ict = read("eurostat_ict_ads")
    countries = pd.read_csv(MAPPING / "countries.csv", keep_default_na=False)
    counts = levels[(levels["role"] == "all") & (levels["experience"] == "all")].set_index("country")["n_all"]

    gaps: dict = {}
    for r in cells.itertuples():
        gaps.setdefault(f"{r.country}|{r.role}|{r.experience}", {})[r.skill_id] = [
            number(r.gap), number(r.low), number(r.high), r.users, r.n, r.country_users, r.country_n, int(r.enough)]
    shares: dict = {}
    for r in demand.itertuples():
        country = "all" if r.country == "All countries" else r.country
        shares.setdefault(f"{country}|{r.role}", {"ads": r.ads})[r.skill_id] = number(r.share)
    known = set(countries["country"])
    shares = {k: v for k, v in shares.items() if k.split("|")[0] in known | {"all"}}
    # With no filter chosen, show the main survey estimate, as in the documents.
    for r in read("survey_skill_gaps").itertuples():
        gaps["all|all|all"][r.skill_id][:3] = [number(r.gap), number(r.low), number(r.high)]
    role_ads: dict = {}
    variants = {"Main: US, yearly pay, employer figure": "all", **{f"US; {x} ads only": x for x in ("analyst", "scientist", "engineer")}}
    for r in read("ad_gap_variants").itertuples():
        if r.variant in variants:
            role_ads.setdefault(variants[r.variant], {})[r.skill_id] = [number(r.gap), number(r.low), number(r.high)]
    alone: dict = {}
    for r in read("skill_gaps_single_country").itertuples():
        if r.low > 0:       # 2 = also after correcting for testing many countries, 1 = only before
            alone.setdefault(r.country, {})[r.skill_id] = 2 if r.p_holm_countries < 0.05 else 1
    pay = {}
    for r in levels.itertuples():
        pay[f"{r.country}|{r.role}|{r.experience}"] = [r.n, r.n_all, *(number(v, 0) for v in (r.median_usd, r.low_usd, r.high_usd, r.p25_usd, r.p75_usd, r.median_ppp))]
    index = {}
    names = {"US": "United States", "GB": "United Kingdom", "DE": "Germany", "CA": "Canada", "AU": "Australia"}
    for code, name in names.items():
        t = trend[trend["country"] == code].iloc[0]
        h = weekly[(weekly["country"] == code) & (weekly["sector"] == "Data & Analytics") & (weekly["week_start"] >= "2023-01-01")]
        f = forecast[forecast["country"] == code]
        index[name] = {"direction": t["direction_past_year"], "year": number(t["change_52w"]),
                       "weeks": h["week_start"].tolist(), "values": [number(v, 1) for v in h["index_value"]],
                       "f_weeks": f["week_start"].tolist(), "forecast": [number(v, 1) for v in f["forecast"]],
                       "low": [number(v, 1) for v in f["low95"]], "high": [number(v, 1) for v in f["high95"]]}
    ict_share = {}
    for name, part in ict.groupby("country"):
        part = part.sort_values("quarter")
        if part["quarter"].iloc[-1] == "2026-Q3" and (part["quarter"] == "2025-Q3").any():
            ict_share[name] = [number(part["ict_share_of_ads_pct"].iloc[-1], 1), number(part.loc[part["quarter"] == "2025-Q3", "ict_share_of_ads_pct"].iloc[0], 1)]
    raw = read("survey_skill_gaps").set_index("skill_id")["raw_gap"]
    payload = {
        "rules": {"min_country": MIN_COUNTRY, "min_users": MIN_USERS, "min_pay": MIN_ROLE_CELL, "common": DEMAND_COMMON, "close": DEMAND_CLOSE, "worthwhile": GAP_WORTHWHILE},
        "countries": [{"name": c, "n": int(counts.get(c, 0))} for c in sorted(known)],
        "skills": [{"id": r.skill_id, "label": r.label, "decision": r.decision, "evidence": r.evidence, "raw": number(raw.get(r.skill_id))} for r in decisions.itertuples()],
        "gaps": gaps, "clear_alone": alone, "us_ads": role_ads, "demand": shares, "pay": pay, "index": index, "ict": ict_share,
        "survey_n": int(decisions["n"].max()), "ads_n": int(decisions["ads_n"].max()),
    }
    payload["role_alone"] = {role: {r.skill_id: [number(r.gap), number(r.low), number(r.high)] for r in g.itertuples()}
                             for role, g in read("role_advice").groupby("role")}
    text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    (DOCS / "data.js").write_text(f"window.SKILLPAY={text};\n", encoding="utf-8")
    (DOCS / ".nojekyll").touch()
    print(f"docs/data.js written ({len(text) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
