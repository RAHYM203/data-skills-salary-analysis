"""Fill docs/templates with numbers from results/ and write the README, the docs and the memo PDF.

{{survey_skill_gaps | skill_id=aws | gap | pct1}}   file, row filter, column, format
{{survey_skill_gaps | skill_id=aws | ci}}           interval from the low and high columns
{{block countries}}                                 table built by block_countries()
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

from .paths import DOCS, RESULTS, ROOT

TARGETS = {"README.md": ROOT / "README.md", "executive_memo.md": DOCS / "executive_memo.md",
           "findings.md": DOCS / "findings.md", "decision_guide.md": DOCS / "decision_guide.md",
           "data_quality.md": DOCS / "data_quality.md", "method.md": DOCS / "method.md", "pay_ranges.md": DOCS / "pay_ranges.md",
           "metrics.md": DOCS / "metrics.md", "decisions.md": DOCS / "decisions.md"}


@lru_cache
def table(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / f"{name}.csv")


def signed(value: float, digits: int) -> str:
    text = f"{abs(value) * 100:.{digits}f}%"
    if float(text[:-1]) == 0:
        return text
    return ("+" if value > 0 else "-") + text


FORMATS = {
    "pct": lambda v: signed(v, 0), "pct1": lambda v: signed(v, 1), "share": lambda v: f"{v:.0%}", "share1": lambda v: f"{v:.1%}",
    "int": lambda v: f"{int(round(v)):,}", "abs": lambda v: f"{abs(v):.0%}",
    "num1": lambda v: f"{v:.1f}", "num2": lambda v: f"{v:.2f}", "num3": lambda v: f"{v:.3f}",
}
ROLE_NAMES = {"analyst": "Data analyst", "scientist": "Data scientist / ML", "engineer": "Data engineer"}


def pick(name: str, filters: str) -> pd.Series:
    rows = table(name)
    for part in re.split(r",\s*(?=\w+=)", filters):  # a comma may also be part of a value
        column, wanted = (x.strip() for x in part.split("="))
        rows = rows[rows[column].astype(str) == wanted]
    if len(rows) != 1:
        raise ValueError(f"{name} [{filters}] matches {len(rows)} rows, expected 1")
    return rows.iloc[0]


def ci(low: float, high: float, digits: int = 1) -> str:
    return f"{signed(low, digits)} to {signed(high, digits)}"


def cell(expression: str) -> str:
    parts = [p.strip() for p in expression.split("|")]
    row = pick(parts[0], parts[1])
    if parts[2].startswith("ci"):
        prefix = parts[2][2:].strip()
        return ci(row[f"{prefix}low"], row[f"{prefix}high"])
    return FORMATS[parts[3]](row[parts[2]])


def markdown(header: list[str], rows: list[list[str]], right: int = 1) -> str:
    align = ["---" if i < right else "---:" for i in range(len(header))]
    return "\n".join("| " + " | ".join(r) + " |" for r in [header, align, *rows])


def block_decisions() -> str:
    d, out = table("decision_guide"), []
    for name in dict.fromkeys(d["decision"]):
        rows = []
        for r in d[d["decision"] == name].itertuples():
            survey = f"{signed(r.gap, 0)} ({ci(r.low, r.high, 0)})" if pd.notna(r.gap) else "not asked"
            rows.append([r.label, survey, f"{int(r.users):,} of {int(r.n):,}" if pd.notna(r.users) else "-",
                         f"{signed(r.ads_gap, 0)} ({ci(r.ads_low, r.ads_high, 0)})", f"{r.demand_share:.0%}", r.evidence])
        out.append(f"### {name}\n\n" + markdown(
            ["Skill", "Survey: adjusted gap (95% interval)", "Survey users", "US job ads: adjusted gap", "Asked for in ads", "Evidence"], rows).replace("---: |\n", "--- |\n", 1))
    return "\n\n".join(out)


def block_ranges() -> str:
    p = table("pay_levels")
    big = p[(p["role"] == "all") & (p["experience"] == "all") & (p["country"] != "all") & (p["n_all"] >= 100)]["country"]
    rows = []
    for country in big:
        for role, name in ROLE_NAMES.items():
            part, row = p[(p["country"] == country) & (p["role"] == role)].set_index("experience"), [country, name]
            if part["median_usd"].isna().all():
                continue
            total = part.loc["all"]
            row.append(f"{total['low_usd'] / 1000:.0f} to {total['high_usd'] / 1000:.0f}")
            for level in ("all", "0-4", "5-9", "10+"):
                m = part.loc[level]
                row.append("not enough data" if pd.isna(m["median_usd"]) else
                           f"{m['p25_usd'] / 1000:.0f} - **{m['median_usd'] / 1000:.0f}** - {m['p75_usd'] / 1000:.0f} (n = {int(m['n'])})")
            rows.append(row)
    return markdown(["Country", "Role", "95% interval of the median, all levels", "All levels", "0-4 years", "5-9 years", "10+ years"], rows, right=2)


def block_ranges_local() -> str:
    d, p = table("local_pay").set_index(["country", "role"]), table("pay_levels")
    big = p[(p["role"] == "all") & (p["experience"] == "all") & (p["country"] != "all") & (p["n_all"] >= 100)]["country"]
    rows = []
    for country in big:
        for role, name in ROLE_NAMES.items():
            if country != "United States" and (country, role) in d.index:
                r = d.loc[(country, role)]
                rows.append([country, name, r["currency"] + ("" if r["local_prices"] else " (US prices used)"),
                             f"{r['p25'] / 1000:,.0f} - **{r['median'] / 1000:,.0f}** - {r['p75'] / 1000:,.0f}", str(int(r["n"])), f"{r['share_2025_2026']:.0%}"])
    return markdown(["Country", "Role", "Currency", "All levels, thousands", "People", "Answers from 2025-2026"], rows, right=3)


def block_roles() -> str:
    d, rows = table("skill_gaps_single_role").set_index(["role", "skill_id"]), []
    for skill, name in (("aws", "AWS"), ("spark", "Apache Spark"), ("snowflake", "Snowflake"), ("bigquery", "BigQuery"), ("kubernetes", "Kubernetes")):
        row = [name]
        for role in ("analyst", "scientist", "engineer"):
            if (role, skill) in d.index:
                r = d.loc[(role, skill)]
                row.append(f"{signed(r['gap'], 0)} ({ci(r['low'], r['high'], 0)}), {int(r['users']):,} of {int(r['n']):,}")
            else:
                row.append("not enough data")
        rows.append(row)
    return markdown(["Skill", "Analysts only", "Scientists / ML only", "Engineers only"], rows)


def block_missing_by_aws() -> str:
    rows = [[str(r.survey_year), f"{r.people:,}", f"{r.users_without_pay:.0%}", f"{r.others_without_pay:.0%}"] for r in table("audit_pay_missing_by_aws").itertuples()]
    return markdown(["Year", "Data professionals who answered the tool questions", "AWS users without pay", "Others without pay"], rows)


def block_examples() -> str:
    out = []
    names = {"analyst": "analyst", "scientist": "data scientist", "engineer": "data engineer", "all": "data professional"}
    known = {"excel": "Excel", "sql": "SQL", "python": "Python", "docker": "Docker", "r": "R", "pandas": "pandas", "sklearn": "scikit-learn"}
    verdicts = table("source_comparison").set_index("skill_id")["verdict"]
    lower = set(verdicts[verdicts == "confirmed lower"].index)
    for e in json.loads((RESULTS / "worked_examples.json").read_text(encoding="utf-8")):
        best, pay = e["paying"][0], e["pay"]
        others = ", ".join(f"{o['label']} ({signed(o['gap'], 0)}, in {o['demand']:.0%} of ads)" for o in e["paying"][1:])
        asked = ", ".join(f"{r['label']} ({r['demand']:.0%})" for r in e["requested"])
        group = f"{names[pay['role']]}s" + (f" with {pay['experience']} years" if pay["experience"] != "all" else " of all levels")
        # Same rule as supported() and answer() in docs/app.js.
        first = [r for r in e["requested"] if r["demand"] >= max(0.25, 2 * best["demand"]) and r["skill_id"] not in lower]
        text = [f"### {e['who']}", "",
                f"Already knows {', '.join(known[k] for k in e['knows'])}. Typical pay is a median of {pay['median'] / 1000:.0f}k USD a year "
                f"({pay['low'] / 1000:.0f}k to {pay['high'] / 1000:.0f}k), based on {pay['n']} {group}.", "",
                f"- Most requested in ads, beyond what they know: {asked}."]
        if first:
            text.append(f"- Learn first: {', '.join(r['label'] for r in first)}. Ads ask for {'them' if len(first) > 1 else 'it'} far more often than for {best['label']}.")
        text.append(f"- {'Consider later' if first else 'Next'}, for pay: {best['label']}. Users earn {best['gap']:.0%} more than similar people "
                    f"(95% interval {ci(best['low'], best['high'], 0)}), and {best['demand']:.0%} of {names[e['role']]} ads in the country name it.")
        if others:
            text.append(f"- Also supported: {others}. These gaps cannot be told apart, so the order follows demand.")
        text += ["", f"The estimate rests on {best['users_country']} {best['label']} users among {best['n_country']} data professionals in the country. "
                 f"Only {best['n_cell']} match country, role and experience at once, so it leans on other countries and groups. "
                 "{{note " + str(len(out) + 1) + "}}"]
        out.append("\n".join(text))
    return "\n\n".join(out)


def block_robustness() -> str:
    d = table("robustness")
    skills = ["aws", "spark", "snowflake", "bigquery", "kubernetes", "r"]
    rows = []
    for name in dict.fromkeys(d["variant"]):
        part = d[d["variant"] == name].set_index("skill_id")
        row = [name, f"{int(part['n'].max()):,}"]
        for s in skills:
            row.append(f"{signed(part.loc[s, 'gap'], 0)} ({ci(part.loc[s, 'low'], part.loc[s, 'high'], 0)})" if s in part.index else "not asked")
        rows.append(row)
    return markdown(["Check", "n", "AWS", "Spark", "Snowflake", "BigQuery", "Kubernetes", "R"], rows)


def block_backtest() -> str:
    d = table("forecast_backtest")
    names = {"US": "United States", "GB": "United Kingdom", "DE": "Germany", "CA": "Canada", "AU": "Australia"}
    trend, rows = table("demand_trend").set_index("country"), []
    for code in names:
        part = d[d["country"] == code].set_index("model")
        published = trend.loc[code, "published_model"]
        best = part.drop("last value")["mae"].idxmin()
        p = part.loc[published]
        rows.append([names[code], f"{part.loc['last value', 'mae']:.1f}", f"{best}: {part.loc[best, 'mae']:.1f}", published,
                     f"{p['mae']:.1f}", f"{p['coverage_80']:.0%}", f"{p['coverage_95']:.0%}", signed(p["error_vs_baseline_last_year"], 0) if published != "last value" else "-"])
    return markdown(["Country", "Baseline error (index points)", "Lowest-error model", "Published", "Its error", "80% range held", "95% range held", "Error against baseline, last 52 weeks"], rows)


def block_funnel() -> str:
    d = table("audit_survey_funnel")
    rows = [[str(int(r.survey_year)), *(f"{int(v):,}" for v in r[2:])] for r in d.itertuples()]
    total = d.drop(columns="survey_year").sum()
    rows.append(["**Total**", *(f"**{int(v):,}**" for v in total)])
    return markdown(["Year", "All responses", "Data roles", "Working", "State pay", "Pay 1k to 1m USD", "Within a factor of 8 of country median", "Usable (experience and tools known)"], rows)


def block_ads_pay() -> str:
    d = table("audit_ads_pay_by_country").sort_values("ads", ascending=False).head(12)
    rows = [[r.country, f"{r.ads:,}", f"{r.share_with_pay:.1%}", f"{r.yearly_pay:,}", f"{r.yearly_pay_from_ai_jobs:,}", f"{r.yearly_pay_other_sites:,}"] for r in d.itertuples()]
    return markdown(["Country", "Ads", "Share with any pay", "Yearly pay", "of which from Ai-Jobs.net", "of which other sites"], rows)


def block_missing_pay() -> str:
    d = table("audit_pay_missing_by_role_year").pivot(index="survey_year", columns="role", values="share_without_pay")
    rows = [[str(y), *(f"{v:.0%}" for v in r)] for y, r in zip(d.index, d[["analyst", "scientist", "engineer", "other roles"]].to_numpy())]
    return markdown(["Year", "Analyst", "Scientist / ML", "Engineer", "Other roles"], rows)


def block_model_tables() -> str:
    rows = [[f"`{r.table_name}`", r.one_row_per, f"`{r.key}`", f"{r.rows:,}"] for r in table("audit_model_tables").itertuples()]
    return markdown(["Table", "One row per", "Key", "Rows"], rows, right=3)


def block_ladder() -> str:
    d = table("gap_ladder").pivot(index="skill_id", columns="step", values="gap")
    rows = [[n, *(signed(v, 0) for v in d.loc[s])] for s, n in (("snowflake", "Snowflake"), ("aws", "AWS"), ("kubernetes", "Kubernetes"), ("bash", "Bash / shell"), ("spark", "Apache Spark"), ("docker", "Docker"), ("bigquery", "BigQuery"), ("r", "R"), ("mysql", "MySQL / MariaDB"))]
    return markdown(["Skill", "Raw", "+ country, year", "+ experience, role, job", "+ other studied skills", "+ number of other tools"], rows)


def block_sources() -> str:
    d = table("source_log")
    rows = [[f"`{r.file}`", f"{r.rows:,}", str(r.columns), str(r.first)[:10], str(r.last)[:10], r.licence] for r in d.itertuples()]
    return markdown(["File", "Rows", "Columns", "From", "To", "Licence"], rows)


CODES = {"United States": "US", "United Kingdom": "GB", "Germany": "DE", "Canada": "CA", "Australia": "AU"}


def country_rows() -> pd.DataFrame:
    g = table("skill_gaps_by_group")
    return g[(g["role"] == "all") & (g["experience"] == "all") & (g["country"] != "all")]


def block_countries() -> str:
    alone, need, trend = table("skill_gaps_single_country"), table("demand_by_skill"), table("demand_trend")
    g, rows = country_rows(), []
    for c in g[g["skill_id"] == "aws"].sort_values("country_n", ascending=False).itertuples():
        own = alone[(alone["country"] == c.country) & (alone["skill_id"] == "aws")].iloc[0]
        shares = [need[(need["country"] == c.country) & (need["role"] == role) & (need["skill_id"] == "aws")]["share"].iloc[0] for role in ("analyst", "engineer")]
        t = trend[trend["country"] == CODES.get(c.country, "")]
        rows.append([c.country, f"{signed(c.gap, 0)} ({ci(c.low, c.high, 0)})", f"{int(c.country_users):,} of {int(c.country_n):,}",
                     "no" if own["low"] <= 0 else "yes" if own["p_holm_countries"] < 0.05 else "weakly", f"{shares[0]:.0%} / {shares[1]:.0%}",
                     f"{t['direction_past_year'].iloc[0]} ({signed(t['change_52w'].iloc[0], 0)})" if len(t) else "no index"])
    return markdown(["Country", "AWS pay gap (95% interval)", "AWS users", "Clear on this country's data alone?",
                     "AWS in 2023 ads: analysts / engineers", "Data jobs advertised, against a year ago"], rows)


def block_countries_other() -> str:
    g, rows = country_rows(), []
    for country in g[g["skill_id"] == "aws"].sort_values("country_n", ascending=False)["country"]:
        row = [country]
        for skill in ("spark", "snowflake", "bigquery", "kubernetes"):
            c = g[(g["country"] == country) & (g["skill_id"] == skill)].iloc[0]
            row.append(f"{signed(c['gap'], 0)} ({ci(c['low'], c['high'], 0)}), {int(c['country_users'])} of {int(c['country_n']):,}" if c["enough"]
                       else f"not enough data ({int(c['country_users'])} users)")
        rows.append(row)
    return markdown(["Country", "Spark", "Snowflake", "BigQuery", "Kubernetes"], rows)


def block_ads_by_role() -> str:
    d, rows = table("ad_gap_variants"), []
    for skill, name in (("python", "Python"), ("sql", "SQL"), ("aws", "AWS"), ("spark", "Apache Spark"), ("snowflake", "Snowflake"), ("bigquery", "BigQuery"),
                        ("tableau", "Tableau"), ("powerbi", "Power BI"), ("excel", "Excel"), ("r", "R")):
        row = [name]
        for variant in ("Main: US, yearly pay, employer figure", "US; analyst ads only", "US; scientist ads only", "US; engineer ads only", "US; ads compared within the same company"):
            c = d[(d["variant"] == variant) & (d["skill_id"] == skill)].iloc[0]
            row.append(f"{signed(c['gap'], 0)} ({ci(c['low'], c['high'], 0)})")
        rows.append(row)
    sizes = d.groupby("variant")["n"].max()
    rows.append(["*Ads*", *(f"{int(sizes[v]):,}" for v in ("Main: US, yearly pay, employer figure", "US; analyst ads only", "US; scientist ads only", "US; engineer ads only", "US; ads compared within the same company"))])
    return markdown(["Skill", "All data ads", "Analyst", "Scientist / ML", "Engineer", "Within the same company"], rows)


def block_hidden() -> str:
    d, names = table("hidden_factor"), {"aws": "AWS", "spark": "Apache Spark", "snowflake": "Snowflake", "bigquery": "BigQuery", "kubernetes": "Kubernetes"}
    rows = [[names[r.skill_id], f"{r.rv_zero:.1%}", f"{r.rv_interval:.1%}", f"{r.experience_band_with_pay:.1%} / {r.experience_band_with_skill:.1%}",
             f"{r.role_fe_with_pay:.1%} / {r.role_fe_with_skill:.1%}", f"{r.company_size_with_pay:.1%} / {r.company_size_with_skill:.1%}"] for r in d.itertuples()]
    return markdown(["Skill", "Needed to bring the gap to zero", "Needed for the interval to touch zero", "Experience (pay / skill)", "Role (pay / skill)", "Company size (pay / skill)"], rows)


BLOCKS = {k[6:]: v for k, v in globals().items() if k.startswith("block_")}


def render(text: str) -> str:
    notes = re.findall(r"<!-- note (\d+): (.*?) -->\n?", text, flags=re.S)
    text = re.sub(r"<!-- note \d+: .*? -->\n?", "", text, flags=re.S)
    text = re.sub(r"\{\{block (\w+)\}\}", lambda m: BLOCKS[m[1]](), text)
    for number, note in notes:
        text = text.replace("{{note " + number + "}}", note.strip())
    return re.sub(r"\{\{(.+?)\}\}", lambda m: cell(m[1]), text)


def rendered() -> dict[Path, str]:
    return {target: render((DOCS / "templates" / name).read_text(encoding="utf-8")) for name, target in TARGETS.items()}


def main() -> None:
    for target, text in rendered().items():
        target.write_text(text, encoding="utf-8", newline="\n")
    from .memo_pdf import build
    build(DOCS / "executive_memo.md", DOCS / "executive_memo.pdf")
    print(f"{len(TARGETS)} documents and the memo PDF written")


if __name__ == "__main__":
    main()
