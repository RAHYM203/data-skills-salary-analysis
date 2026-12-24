"""Draw the charts in docs/img from results/."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

from .paths import IMG, RESULTS

BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#d9571a", "#191919", "#666666", "#e4e4e4"
PCT = FuncFormatter(lambda v, _: "0%" if abs(v) < 1e-9 else f"{v:+.0%}")
COUNTRY = {"US": "United States", "GB": "United Kingdom", "DE": "Germany", "CA": "Canada", "AU": "Australia"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK, "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True, "svg.hashsalt": "skillpay"})


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / f"{name}.csv")


def finish(fig, name: str, title: str, subtitle: str, source: str) -> None:
    """Add the title and source line, placed in inches so they never overlap the plot."""
    height = fig.get_size_inches()[1]
    lines = title.count("\n") + 1
    fig.text(0.02, 1 - 0.12 / height, title, fontsize=13.5, fontweight="bold", va="top", linespacing=1.25)
    fig.text(0.02, 1 - (0.2 + 0.27 * lines) / height, subtitle, fontsize=9.5, color=MUTED, va="top", linespacing=1.35)
    fig.text(0.02, 0.1 / height, source, fontsize=7.8, color=MUTED, va="bottom", linespacing=1.35)
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / f"{name}.png", dpi=170, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def canvas(width, height, top, bottom, left=0.25, right=0.97, **kwargs):
    fig, axes = plt.subplots(figsize=(width, height), **kwargs)
    fig.subplots_adjust(left=left, right=right, top=1 - top / height, bottom=bottom / height)
    return fig, axes


def raw_vs_adjusted() -> None:
    d = read("survey_skill_gaps").sort_values("gap").reset_index(drop=True)
    fig, ax = canvas(8.6, 8.0, 1.3, 1.05)
    y = np.arange(len(d))
    ax.axvline(0, color=MUTED, lw=1)
    ax.hlines(y, d["raw_gap"], d["gap"], color=GRID, lw=2.5, zorder=1)
    ax.scatter(d["raw_gap"], y, s=46, facecolor="white", edgecolor=ORANGE, lw=1.8, zorder=3, label="Raw difference")
    ax.hlines(y, d["low"], d["high"], color=BLUE, lw=2, zorder=2)
    ax.scatter(d["gap"], y, s=52, color=BLUE, zorder=4, label="After adjustment, with 95% interval")
    ax.set_yticks(y, d["label"])
    ax.xaxis.set_major_formatter(PCT)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.tick_params(length=0)
    ax.set_xlabel("Pay difference: people who use the skill compared with people who do not")
    ax.legend(loc="lower right", frameon=False)
    snow = d.set_index("skill_id").loc["snowflake"]
    i = d.index[d["skill_id"] == "snowflake"][0]
    ax.annotate(f"{snow['raw_gap']:+.0%} raw, {snow['gap']:+.0%} adjusted", (snow["raw_gap"], i), xytext=(0, 9),
                textcoords="offset points", fontsize=8.5, color=MUTED, ha="right")
    finish(fig, "raw_vs_adjusted", "The largest raw pay gaps shrink sharply\nafter comparing similar people",
           "Data analysts, data scientists and data engineers. Adjusted for country, year, experience, role, education,\n"
           "company size, remote work, employment type, the other skills shown and the number of other tools listed.",
           f"Stack Overflow Developer Survey 2023-2026, {d['n'].max():,} data professionals (3,412 for skills asked only in 2023-2024; 2,842 for Databricks).\n"
           "Average differences between groups, not the effect of learning a skill. Pay in June 2026 US dollars.")


def survey_vs_ads() -> None:
    d = read("source_comparison")
    d = d[d["in_survey"]].sort_values("survey_gap").reset_index(drop=True)
    fig, axes = canvas(9.2, 8.2, 1.55, 1.25, ncols=2, sharey=True, left=0.25)
    y = np.arange(len(d))
    confirmed = d["verdict"].str.startswith("confirmed")
    for ax, prefix, name in ((axes[0], "survey", "Survey: what people say they earn"), (axes[1], "ads", "Job ads: what US employers offer")):
        for on, colour in ((True, BLUE), (False, "#a3a3a3")):
            m = (confirmed == on).to_numpy()
            ax.hlines(y[m], d.loc[m, f"{prefix}_low"], d.loc[m, f"{prefix}_high"], color=colour, lw=2)
            ax.scatter(d.loc[m, f"{prefix}_gap"], y[m], color=colour, s=46, zorder=3,
                       label="Confirmed: both sources agree, both intervals exclude zero" if on else "Not confirmed")
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_title(name, fontsize=10, loc="left", color=INK)
        ax.set_xlim(-0.13, 0.165)
        ax.xaxis.set_major_formatter(PCT)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.tick_params(length=0)
        ax.set_xlabel("Adjusted pay difference, 95% interval")
    axes[0].set_yticks(y, d["label"])
    for tick, on in zip(axes[0].get_yticklabels(), confirmed):
        tick.set_fontweight("bold" if on else "normal")
    axes[1].legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(-0.05, -0.075), ncol=2, frameon=False, fontsize=9)
    up = d[d["verdict"] == "confirmed higher"].sort_values("survey_gap", ascending=False)["label"].tolist()
    finish(fig, "survey_vs_ads", f"{', '.join(up[:-1])} and {up[-1]} go with higher pay\nin both sources, but the gap in job ads is much smaller",
           "The same 22 skills in two independent sources. Bold: confirmed in both.\n"
           "Pay in ads outside the US is mostly a website's estimate, so only US ads with an employer's figure are used.",
           f"Survey: {int(d['survey_n'].max()):,} data professionals worldwide, 2023-2026. Ads: {int(d['ads_n'].max()):,} US data-job ads with yearly pay, 2023.\n"
           "The two sources measure different things (total pay of people in post; advertised pay) and are never averaged.")


def pay_vs_demand() -> None:
    d = read("decision_guide")
    ads = int(read("demand_by_skill").query("country == 'All countries' and role == 'all'")["ads"].iloc[0])
    d["x"], d["y"] = d["demand_share"], d["gap"]
    d = d[d["y"].notna()]
    fig, ax = canvas(8.6, 6.2, 1.35, 1.1, left=0.11)
    high = d["decision"] == "Best supported for higher pay"
    ax.axhline(0, color=MUTED, lw=1)
    for m, colour, size, name in ((~high, "#8f8f8f", 44, "Other skills"), (high, BLUE, 70, "Best supported for higher pay")):
        ax.vlines(d.loc[m, "x"], d.loc[m, "low"], d.loc[m, "high"], color=colour, lw=1, alpha=0.45)
        ax.scatter(d.loc[m, "x"], d.loc[m, "y"], color=colour, s=size, zorder=3, label=name, edgecolor="white", lw=1)
    offsets = {"aws": (8, 6), "spark": (-8, -14), "snowflake": (8, 4), "sql": (-6, 8), "python": (-8, -14), "azure": (8, 4), "r": (8, -4),
               "java": (8, 4), "bigquery": (-4, 34), "kubernetes": (6, -32), "databricks": (8, -4), "mysql": (6, -12), "hadoop": (8, 2)}
    for r in d.itertuples():
        if r.skill_id in offsets:
            dx, dy = offsets[r.skill_id]
            ax.annotate(r.label, (r.x, r.y), xytext=(dx, dy), textcoords="offset points", fontsize=9,
                        arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.7, "shrinkB": 3} if abs(dy) > 13 else None,
                        ha="left" if dx > 0 else "right", color=INK, fontweight="bold" if r.decision == "Best supported for higher pay" else "normal")
    ax.set_xlim(-0.012, 0.66)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.yaxis.set_major_formatter(PCT)
    ax.grid(color=GRID, lw=0.8)
    ax.tick_params(length=0)
    ax.set_xlabel("Share of data-job ads that ask for the skill, 2023")
    ax.set_ylabel("Adjusted pay difference in the survey")
    ax.legend(loc="upper right", frameon=False)
    finish(fig, "pay_vs_demand", "SQL and Python are requested most,\nbut survey pay is higher with AWS, Spark and Snowflake",
           "Similar people compared. Lines are 95% intervals.\n"
           "In US job ads, which are not shown here, Python also goes with higher pay.",
           f"Survey 2023-2026 ({int(d['n'].max()):,} data professionals) and {ads:,} data-job ads worldwide that list skills, 2023.\n"
           "Excel, Power BI and Tableau are not in the survey and are therefore not shown.")


def countries() -> None:
    pooled = read("skill_gaps_by_group").query("skill_id == 'aws' and role == 'all' and experience == 'all' and enough")
    single = read("skill_gaps_single_country").query("skill_id == 'aws'").set_index("country")
    d = pooled[pooled["country"] != "all"].sort_values("country_n").reset_index(drop=True)
    overall = pooled[pooled["country"] == "all"].iloc[0]
    fig, ax = canvas(8.6, 6.8, 1.5, 1.3, left=0.27)
    y = np.arange(len(d))
    own = single.loc[d["country"]]
    ax.axvline(0, color=MUTED, lw=1)
    ax.axvline(overall["gap"], color=BLUE, lw=1, ls=(0, (4, 3)))
    ax.hlines(y - 0.17, own["low"], own["high"], color=ORANGE, lw=1.6)
    ax.scatter(own["gap"], y - 0.17, s=38, facecolor="white", edgecolor=ORANGE, lw=1.6, zorder=3, label="This country's data alone")
    ax.hlines(y + 0.17, d["low"], d["high"], color=BLUE, lw=2.2)
    ax.scatter(d["gap"], y + 0.17, s=46, color=BLUE, zorder=3, label="Sharing information between countries")
    ax.set_yticks(y, [f"{c}  (n = {n:,})" for c, n in zip(d["country"], d["country_n"])])
    ax.xaxis.set_major_formatter(PCT)
    ax.set_xlim(-0.3, 0.7)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.tick_params(length=0)
    ax.set_xlabel("Adjusted pay difference for AWS users, 95% interval")
    ax.legend(loc="upper center", bbox_to_anchor=(0.36, -0.11), ncol=2, frameon=False)
    alone = own[own["low"] > 0].sort_values("p").index.tolist()
    finish(fig, "aws_by_country", "Only three countries show the AWS difference\non their own data; the rest lean on shared data",
           f"On its own data, the interval is above zero in: {', '.join(alone)} \n(only the first after correcting for testing 12 countries).\n"
           "Blue estimates lean on other countries, so they are similar. Dashed line: all countries.",
           "Stack Overflow Developer Survey 2023-2026, data professionals. Countries with at least 100 respondents.")


def pay_levels() -> None:
    d = read("pay_levels").query("role == 'all' and experience == 'all' and country != 'all' and n >= 100")
    d = d.sort_values("median_usd").reset_index(drop=True)
    fig, ax = canvas(8.6, 6.4, 0.85, 1.35, left=0.27)
    y = np.arange(len(d))
    ax.barh(y + 0.2, d["median_usd"], height=0.36, color=BLUE, label="US dollars at market exchange rates")
    ax.barh(y - 0.2, d["median_ppp"], height=0.36, color="#f4a582", label="What it buys (purchasing power, US prices)")
    for side, unit in ((0.2, "usd"), (-0.2, "ppp")):
        ax.hlines(y + side, d[f"low_{unit}"], d[f"high_{unit}"], color=INK, lw=1.1)
    ax.set_yticks(y, [f"{c}  (n = {n:,})" for c, n in zip(d["country"], d["n"])])
    ax.set_xlim(0, 175000)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1000:.0f}k"))
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.tick_params(length=0)
    ax.set_xlabel("Median yearly pay before tax, June 2026 dollars; black line: 95% interval")
    ax.legend(loc="upper center", bbox_to_anchor=(0.36, -0.11), ncol=2, frameon=False)
    finish(fig, "pay_levels", "Purchasing power narrows the pay gap between countries",
           "Median pay of employees: data analysts, data scientists and data engineers.",
           "Stack Overflow Developer Survey 2023-2026; World Bank PPP (household consumption) and consumer prices.\n"
           "Medians mix roles and experience levels, which differ between countries.")


def forecast() -> None:
    history, future = read("demand_index_weekly"), read("forecast")
    trend = read("demand_trend").set_index("country")
    history = history[history["sector"] == "Data & Analytics"]
    fig, axes = canvas(9.6, 6.2, 1.65, 0.75, left=0.06, right=0.985, nrows=2, ncols=3, sharey=True)
    fig.subplots_adjust(hspace=0.42, wspace=0.08)
    names = {"last value": "last value (baseline)", "recent trend": "recent trend", "damped smoothing": "damped trend"}
    for ax, code in zip(axes.flat, ["US", "GB", "DE", "CA", "AU"]):
        h, f = history[history["country"] == code], future[future["country"] == code]
        hd, fd = pd.to_datetime(h["week_start"]), pd.to_datetime(f["week_start"])
        recent = hd >= "2023-01-01"
        ax.axhline(100, color=MUTED, lw=0.8, ls=(0, (3, 3)))
        ax.plot(hd[recent], h.loc[recent, "index_value"], color=INK, lw=1.6)
        ax.fill_between(fd, f["low95"], f["high95"], color=BLUE, alpha=0.18, lw=0)
        ax.fill_between(fd, f["low80"], f["high80"], color=BLUE, alpha=0.32, lw=0)
        ax.plot(fd, f["forecast"], color=BLUE, lw=2)
        t = trend.loc[code]
        ax.set_title(f"{COUNTRY[code]}: {t['change_52w']:+.0%} in a year", fontsize=10, loc="left", fontweight="bold")
        ax.text(0.985, 0.95, f"Forecast: {names[t['published_model']]}", transform=ax.transAxes, fontsize=8, color=MUTED, ha="right", va="top")
        ax.set_ylim(0, 190)
        ax.set_xticks(pd.to_datetime(["2023-01-01", "2024-01-01", "2025-01-01", "2026-01-01", "2027-01-01"]), ["2023", "2024", "2025", "2026", "2027"])
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.tick_params(length=0)
    key = axes.flat[5]
    key.axis("off")
    key.text(0.05, 0.98, "Reading the charts", fontweight="bold", va="top", transform=key.transAxes)
    key.text(0.05, 0.84, "100 = level of 1 February 2020\nBlack: weekly index\nBlue line: 12-week forecast\nBlue bands: 80% and 95% ranges\n"
             "An index, not a number of jobs, so\ncountries' levels cannot be compared.", va="top", fontsize=9, color=MUTED,
             linespacing=1.45, transform=key.transAxes)
    falling = [COUNTRY[c] for c in ("DE", "GB", "CA", "US", "AU") if trend.loc[c, "direction_past_year"] == "lower"]
    slightly = [COUNTRY[c] for c in ("DE", "GB", "CA", "US", "AU") if trend.loc[c, "direction_past_year"] == "slightly lower"]
    flat = [COUNTRY[c] for c in ("DE", "GB", "CA", "US", "AU") if not trend.loc[c, "direction_past_year"].endswith("lower")]
    finish(fig, "demand_forecast", f"Fewer data and analytics jobs are advertised than a year ago in {' and '.join(falling)},\nslightly fewer in {' and '.join(slightly)}",
           f"About the same: {', '.join(flat)}. Average of the last four weeks against a year earlier.\n"
           "Indeed job-postings index for the occupation group \"Data & Analytics\". The index covers an occupation, not single skills.\n"
           "A model replaces the last-value baseline only where it clearly beat it, also in the last year.",
           "Indeed Hiring Lab Job Postings Index, seasonally adjusted, weekly averages to the week of 23 November 2026. CC BY 4.0.")


def robustness() -> None:
    d = read("robustness")
    skills = [("aws", "AWS"), ("spark", "Apache Spark"), ("snowflake", "Snowflake"), ("bigquery", "BigQuery"), ("r", "R")]
    order = list(dict.fromkeys(d["variant"]))
    fig, axes = canvas(11.6, 5.4, 1.2, 0.95, left=0.375, right=0.985, ncols=len(skills), sharey=True)
    fig.subplots_adjust(wspace=0.1)
    y = np.arange(len(order))[::-1]
    for ax, (skill, label) in zip(axes, skills):
        part = d[d["skill_id"] == skill].set_index("variant").reindex(order)
        ax.axvline(0, color=MUTED, lw=1)
        for i, name in enumerate(order):
            row = part.loc[name]
            if pd.isna(row["gap"]):
                ax.text(0, y[i], "not asked", fontsize=8, color=MUTED, ha="center", va="center", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
                continue
            colour = BLUE if row["low"] * row["high"] > 0 else "#a3a3a3"
            ax.hlines(y[i], row["low"], row["high"], color=colour, lw=2)
            ax.scatter(row["gap"], y[i], color=colour, s=34, zorder=3)
        ax.set_title(label, fontsize=10, loc="left", fontweight="bold")
        ax.set_xlim(-0.28, 0.3)
        ax.set_xticks([-0.2, 0, 0.2])
        ax.xaxis.set_major_formatter(PCT)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.tick_params(length=0)
    sizes = d.groupby("variant")["n"].max()
    axes[0].set_yticks(y, [f"{v} (n = {sizes[v]:,})" for v in order], fontsize=8.5)
    fig.text(0.68, 0.42 / 5.4, "Adjusted pay difference, 95% interval; grey when the interval includes zero", ha="center", fontsize=9, color=MUTED)
    finish(fig, "robustness", "AWS stays positive in every check and in every survey year alone",
           "The main survey result repeated with other outlier rules, periods and groups of people.",
           "Stack Overflow Developer Survey, data professionals.")


def main() -> None:
    for draw in (raw_vs_adjusted, survey_vs_ads, pay_vs_demand, countries, pay_levels, forecast, robustness):
        draw()
    print(f"7 charts written to {IMG}")


if __name__ == "__main__":
    main()
