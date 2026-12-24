"""Draw the charts in docs/img from results/."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter

from .paths import IMG, RESULTS, ROOT

# Green: higher pay or the main estimate. Orchid: lower pay. Grey: no clear difference.
GREEN, ORCHID, GREY, INK, MUTED, GRID = "#0a7d4f", "#c0399f", "#8e8e93", "#1d1d1f", "#6a6a6f", "#e5e5ea"
PAGE = "#f5f5f7"
TINT = {GREEN: "#b4dcc8", ORCHID: "#efc3e5", GREY: "#dcdce1"}
PCT = FuncFormatter(lambda v, _: "0%" if abs(v) < 1e-9 else f"{v:+.0%}")
COUNTRY = {"US": "United States", "GB": "United Kingdom", "DE": "Germany", "CA": "Canada", "AU": "Australia"}
for font in sorted((ROOT / "src" / "skillpay" / "fonts").glob("*.otf")):
    font_manager.fontManager.addfont(font)
plt.rcParams.update({"font.family": "Inter", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK, "text.color": INK, "axes.spines.top": False, "axes.spines.bottom": False,
                     "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True, "axes.facecolor": "none", "svg.hashsalt": "skillpay"})


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / f"{name}.csv")


def card(fig, bottom: float, top: float) -> None:
    """Add a white rounded panel behind the plot. Heights are in inches."""
    width = fig.get_size_inches()[0]
    fig.add_artist(FancyBboxPatch((0.18, bottom), width - 0.36, top - bottom, boxstyle="round,pad=0,rounding_size=0.14",
                                  transform=fig.dpi_scale_trans, facecolor="white", edgecolor="none", zorder=-1))


def finish(fig, name: str, title: str, subtitle: str, source: str, one_card: bool = True) -> None:
    """Add the title and source line, placed in inches so they never overlap the plot."""
    width, height = fig.get_size_inches()
    left = 0.2 / width
    lines = title.count("\n") + 1
    if one_card:
        boxes = [ax.get_tightbbox(fig.canvas.get_renderer()) for ax in fig.axes]
        card(fig, min(b.y0 for b in boxes) / fig.dpi - 0.14, max(b.y1 for b in boxes) / fig.dpi + 0.14)
    fig.text(left, 1 - 0.2 / height, title, fontsize=16, fontweight="semibold", va="top", linespacing=1.2)
    fig.text(left, 1 - (0.3 + 0.29 * lines) / height, subtitle, fontsize=9.5, color=MUTED, va="top", linespacing=1.35)
    fig.text(left, 0.14 / height, source, fontsize=7.8, color=MUTED, va="bottom", linespacing=1.35)
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / f"{name}.png", dpi=170, facecolor=PAGE, metadata={"Software": None})
    plt.close(fig)


def canvas(width, height, top, bottom, left=0.25, right=0.97, **kwargs):
    fig, axes = plt.subplots(figsize=(width, height), **kwargs)
    fig.subplots_adjust(left=left, right=right, top=1 - top / height, bottom=bottom / height)
    return fig, axes


def percent(value: float) -> str:
    return f"{value:+.1%}" if abs(value) < 0.005 else f"{value:+.0%}"


def direction(low, high) -> np.ndarray:
    """Colour of an estimate: grey when its interval includes zero."""
    return np.where(np.asarray(low) > 0, GREEN, np.where(np.asarray(high) < 0, ORCHID, GREY))


def estimates(ax, y, low, value, high, colours, height=0.42, size=50) -> None:
    """Draw each 95% interval as a light band and its estimate as a dot. Set the axis limits first."""
    colours = np.broadcast_to(colours, len(y))
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    box = ax.get_window_extent()
    x_per_y = (x1 - x0) / box.width / (abs(y1 - y0) / box.height)  # makes the rounded ends circular
    for at, lo, hi, colour in zip(y, low, high, colours):
        radius = min(height / 2 * x_per_y, (hi - lo) / 2)
        ax.add_patch(FancyBboxPatch((lo, at - height / 2), hi - lo, height, boxstyle=f"round,pad=0,rounding_size={radius}",
                                    mutation_aspect=1 / x_per_y, facecolor=TINT[colour], edgecolor="none", zorder=2))
    ax.scatter(value, y, s=size, color=colours, edgecolor="white", lw=1.2, zorder=4)


def raw_vs_adjusted() -> None:
    d = read("survey_skill_gaps").sort_values("gap", ascending=False)
    d["colour"] = direction(d["low"], d["high"])
    fig, ax = canvas(9.2, 11.4, 2.1, 1.15, left=0.27, right=0.71)
    ax.set_xlim(-0.25, 0.48)
    ax.set_ylim(len(d) + 4.2, -0.6)
    right = ax.get_yaxis_transform()
    y = 0.0
    for colour, name in ((GREEN, "Higher pay"), (GREY, "No clear difference"), (ORCHID, "Lower pay")):
        group = d[d["colour"] == colour]
        ax.text(-0.5, y, name, transform=right, fontsize=11.5, fontweight="semibold", va="center")
        rows = y + 1.15 + np.arange(len(group))
        edges = ax.transData.transform([(0, rows[-1] + 0.55), (0, rows[0] - 0.55)])[:, 1] / fig.dpi
        card(fig, *edges)
        ax.hlines(rows[1:] - 0.5, -0.5, 1.56, transform=right, color=GRID, lw=0.8, clip_on=False, zorder=0)
        ax.vlines(0, rows[0] - 0.5, rows[-1] + 0.5, color=MUTED, lw=1, zorder=1)
        ax.hlines(rows, group["raw_gap"], group["gap"], color=GREY, lw=1.1, zorder=3)
        ax.scatter(group["raw_gap"], rows, s=36, marker="D", facecolor="white", edgecolor=INK, lw=1.3, zorder=3)
        estimates(ax, rows, group["low"], group["gap"], group["high"], colour)
        for i, skill in zip(rows, group.itertuples()):
            ax.text(-0.5, i, skill.label, transform=right, va="center")
            ax.text(1.115, i, percent(skill.raw_gap), transform=right, va="center", ha="right", color=MUTED)
            ax.text(1.28, i, percent(skill.gap), transform=right, va="center", ha="right", fontweight="semibold")
            ax.text(1.31, i, f"{percent(skill.low)} to {percent(skill.high)}", transform=right, va="center", color=MUTED, fontsize=9)
        y = rows[-1] + 1.3
    for x, text, align in ((1.115, "Raw", "right"), (1.28, "Adjusted", "right"), (1.31, "95% interval", "left")):
        ax.text(x, 0, text, transform=right, va="center", ha=align, fontsize=9, color=MUTED)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(PCT)
    ax.tick_params(length=0)
    ax.set_xlabel("Pay difference: people who use the skill compared with people who do not")
    key = fig.add_axes([0.022, 1 - 1.86 / 11.4, 0.7, 0.3 / 11.4])
    key.set(xlim=(0, 10), ylim=(-1, 1))
    key.axis("off")
    key.scatter(0.15, 0, s=36, marker="D", facecolor="white", edgecolor=INK, lw=1.3)
    key.text(0.4, 0, "Raw difference", va="center")
    estimates(key, [0], [2.9], [3.35], [3.8], GREEN, height=1.1)
    key.text(4.0, 0, "After adjustment, with 95% interval", va="center")
    finish(fig, "raw_vs_adjusted", "The largest raw pay gaps shrink sharply\nafter comparing similar people",
           "Data analysts, data scientists and data engineers. Adjusted for country, year, experience, role, education,\n"
           "company size, remote work, employment type, the other skills shown and the number of other tools listed.",
           f"Stack Overflow Developer Survey 2023-2026, {d['n'].max():,} data professionals (3,412 for skills asked only in 2023-2024; 2,842 for Databricks).\n"
           "Average differences between groups, not the effect of learning a skill. Pay in June 2026 US dollars.", one_card=False)


def survey_vs_ads() -> None:
    d = read("source_comparison")
    d = d[d["in_survey"]].sort_values("survey_gap").reset_index(drop=True)
    fig, axes = canvas(9.2, 8.8, 1.9, 1.5, ncols=2, sharey=True, left=0.26, right=0.95)
    y = np.arange(len(d))
    confirmed = d["verdict"].str.startswith("confirmed")
    colours = d["verdict"].map({"confirmed higher": GREEN, "confirmed lower": ORCHID}).fillna(GREY)
    for ax, prefix, name in ((axes[0], "survey", "Survey: what people say they earn"), (axes[1], "ads", "Job ads: what US employers offer")):
        ax.set(xlim=(-0.13, 0.165), ylim=(-0.7, len(d) - 0.3))
        estimates(ax, y, d[f"{prefix}_low"], d[f"{prefix}_gap"], d[f"{prefix}_high"], colours)
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_title(name, fontsize=10, loc="left", color=INK)
        ax.xaxis.set_major_formatter(PCT)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.tick_params(length=0)
        ax.set_xlabel("Adjusted pay difference, 95% interval")
    axes[0].set_yticks(y, d["label"])
    for tick, on in zip(axes[0].get_yticklabels(), confirmed):
        tick.set_fontweight("semibold" if on else "normal")
    handles = [axes[0].scatter([], [], s=50, color=c, label=t) for c, t in ((GREEN, "Higher pay in both"), (ORCHID, "Lower pay in both"), (GREY, "Not confirmed"))]
    axes[1].legend(handles=handles, loc="upper center", bbox_to_anchor=(-0.05, -0.075), ncol=3, frameon=False, fontsize=9)
    up = d[d["verdict"] == "confirmed higher"].sort_values("survey_gap", ascending=False)["label"].tolist()
    finish(fig, "survey_vs_ads", f"{', '.join(up[:-1])} and {up[-1]} go with higher pay\nin both sources, but the gap in job ads is much smaller",
           "The same 22 skills in two independent sources. Bold: confirmed, so both sources agree and both intervals exclude zero.\n"
           "Pay in ads outside the US is mostly a website's estimate, so only US ads with an employer's figure are used.",
           f"Survey: {int(d['survey_n'].max()):,} data professionals worldwide, 2023-2026. Ads: {int(d['ads_n'].max()):,} US data-job ads with yearly pay, 2023.\n"
           "The two sources measure different things (total pay of people in post; advertised pay) and are never averaged.")


def pay_vs_demand() -> None:
    d = read("decision_guide")
    ads = int(read("demand_by_skill").query("country == 'All countries' and role == 'all'")["ads"].iloc[0])
    d["x"], d["y"] = d["demand_share"], d["gap"]
    d = d[d["y"].notna()]
    fig, ax = canvas(8.6, 6.8, 1.7, 1.35, left=0.125, right=0.95)
    high = d["decision"] == "Best supported for higher pay"
    ax.axhline(0, color=MUTED, lw=1)
    for m, colour, size, name in ((~high, GREY, 44, "Other skills"), (high, GREEN, 70, "Best supported for higher pay")):
        ax.vlines(d.loc[m, "x"], d.loc[m, "low"], d.loc[m, "high"], color=TINT[colour], lw=4, capstyle="butt")
        ax.scatter(d.loc[m, "x"], d.loc[m, "y"], color=colour, s=size, zorder=3, label=name, edgecolor="white", lw=1)
    offsets = {"aws": (8, 6), "spark": (12, -12), "snowflake": (8, 4), "sql": (9, -3), "python": (-9, -3), "azure": (8, 4), "r": (8, -4),
               "java": (8, 4), "bigquery": (-4, 34), "kubernetes": (3, 62), "databricks": (8, -4), "mysql": (6, -12), "hadoop": (8, 2)}
    for r in d.itertuples():
        if r.skill_id in offsets:
            dx, dy = offsets[r.skill_id]
            ax.annotate(r.label, (r.x, r.y), xytext=(dx, dy), textcoords="offset points", fontsize=9,
                        arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.7, "shrinkB": 3} if abs(dy) > 30 else None,
                        ha="left" if dx > 0 else "right", color=INK, fontweight="semibold" if r.decision == "Best supported for higher pay" else "normal")
    ax.set_xlim(-0.012, 0.66)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.yaxis.set_major_formatter(PCT)
    ax.grid(color=GRID, lw=0.8)
    ax.tick_params(length=0)
    ax.set_xlabel("Share of data-job ads that ask for the skill, 2023")
    ax.set_ylabel("Adjusted pay difference in the survey")
    ax.legend(loc="upper right", frameon=False)
    finish(fig, "pay_vs_demand", "SQL and Python are requested most,\nbut survey pay is higher with AWS, Spark and Snowflake",
           "Similar people compared. Bands are 95% intervals.\n"
           "In US job ads, which are not shown here, Python also goes with higher pay.",
           f"Survey 2023-2026 ({int(d['n'].max()):,} data professionals) and {ads:,} data-job ads worldwide that list skills, 2023.\n"
           "Excel, Power BI and Tableau are not in the survey and are therefore not shown.")


def countries() -> None:
    pooled = read("skill_gaps_by_group").query("skill_id == 'aws' and role == 'all' and experience == 'all' and enough")
    single = read("skill_gaps_single_country").query("skill_id == 'aws'").set_index("country")
    d = pooled[pooled["country"] != "all"].sort_values("country_n").reset_index(drop=True)
    overall = pooled[pooled["country"] == "all"].iloc[0]
    fig, ax = canvas(8.6, 7.3, 1.95, 1.5, left=0.29, right=0.95)
    y = np.arange(len(d))
    own = single.loc[d["country"]]
    ax.set(xlim=(-0.3, 0.7), ylim=(-0.6, len(d) - 0.4))
    ax.axvline(0, color=MUTED, lw=1)
    ax.axvline(overall["gap"], color=MUTED, lw=1.2, ls=(0, (4, 3)))
    ax.hlines(y - 0.2, own["low"], own["high"], color=GREY, lw=1.4)
    ax.scatter(own["gap"], y - 0.2, s=32, marker="D", facecolor="white", edgecolor=INK, lw=1.3, zorder=3, label="This country's data alone")
    estimates(ax, y + 0.17, d["low"], d["gap"], d["high"], GREEN, height=0.34)
    ax.scatter([], [], s=50, color=GREEN, label="Sharing information between countries")
    ax.set_yticks(y, [f"{c}  (n = {n:,})" for c, n in zip(d["country"], d["country_n"])])
    ax.xaxis.set_major_formatter(PCT)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.tick_params(length=0)
    ax.set_xlabel("Adjusted pay difference for AWS users, 95% interval")
    ax.legend(loc="upper center", bbox_to_anchor=(0.36, -0.11), ncol=2, frameon=False)
    alone = own[own["low"] > 0].sort_values("p").index.tolist()
    finish(fig, "aws_by_country", "Only three countries show the AWS difference\non their own data; the rest lean on shared data",
           f"On its own data, the interval is above zero in: {', '.join(alone)} \n(only the first after correcting for testing 12 countries).\n"
           "Green estimates lean on other countries, so they are similar. Dashed line: all countries.",
           "Stack Overflow Developer Survey 2023-2026, data professionals. Countries with at least 100 respondents.")


def pay_levels() -> None:
    d = read("pay_levels").query("role == 'all' and experience == 'all' and country != 'all' and n >= 100")
    d = d.sort_values("median_usd").reset_index(drop=True)
    fig, ax = canvas(8.6, 6.9, 1.2, 1.6, left=0.29, right=0.95)
    y = np.arange(len(d))
    ax.barh(y + 0.2, d["median_usd"], height=0.36, color=GREEN, label="US dollars at market exchange rates")
    ax.barh(y - 0.2, d["median_ppp"], height=0.36, color=TINT[GREEN], label="What it buys (purchasing power, US prices)")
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
    fig, axes = canvas(9.6, 6.9, 2.2, 0.95, left=0.075, right=0.965, nrows=2, ncols=3, sharey=True)
    fig.subplots_adjust(hspace=0.42, wspace=0.08)
    names = {"last value": "last value (baseline)", "recent trend": "recent trend", "damped smoothing": "damped trend"}
    for ax, code in zip(axes.flat, ["US", "GB", "DE", "CA", "AU"]):
        h, f = history[history["country"] == code], future[future["country"] == code]
        hd, fd = pd.to_datetime(h["week_start"]), pd.to_datetime(f["week_start"])
        recent = hd >= "2023-01-01"
        ax.axhline(100, color=MUTED, lw=0.8, ls=(0, (3, 3)))
        ax.plot(hd[recent], h.loc[recent, "index_value"], color=INK, lw=1.6)
        ax.fill_between(fd, f["low95"], f["high95"], color=GREEN, alpha=0.18, lw=0)
        ax.fill_between(fd, f["low80"], f["high80"], color=GREEN, alpha=0.32, lw=0)
        ax.plot(fd, f["forecast"], color=GREEN, lw=2)
        t = trend.loc[code]
        ax.set_title(f"{COUNTRY[code]}: {t['change_52w']:+.0%} in a year", fontsize=10, loc="left", fontweight="semibold")
        ax.text(0.985, 0.95, f"Forecast: {names[t['published_model']]}", transform=ax.transAxes, fontsize=8, color=MUTED, ha="right", va="top")
        ax.set_ylim(0, 190)
        ax.set_xticks(pd.to_datetime(["2023-01-01", "2024-01-01", "2025-01-01", "2026-01-01", "2027-01-01"]), ["2023", "2024", "2025", "2026", "2027"])
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.tick_params(length=0)
    key = axes.flat[5]
    key.axis("off")
    key.text(0.05, 0.98, "Reading the charts", fontweight="semibold", va="top", transform=key.transAxes)
    key.text(0.05, 0.84, "100 = level of 1 February 2020\nBlack: weekly index\nGreen line: 12-week forecast\nGreen bands: 80% and 95% ranges\n"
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
    fig, axes = canvas(11.6, 5.9, 1.4, 1.15, left=0.385, right=0.965, ncols=len(skills), sharey=True)
    fig.subplots_adjust(wspace=0.1)
    y = np.arange(len(order))[::-1]
    for ax, (skill, label) in zip(axes, skills):
        part = d[d["skill_id"] == skill].set_index("variant").reindex(order)
        ax.axvline(0, color=MUTED, lw=1)
        ax.set(xlim=(-0.28, 0.3), ylim=(-0.7, len(order) - 0.3))
        for i, name in enumerate(order):
            row = part.loc[name]
            if pd.isna(row["gap"]):
                ax.text(0, y[i], "not asked", fontsize=8, color=MUTED, ha="center", va="center", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
                continue
            estimates(ax, y[i:i + 1], [row["low"]], [row["gap"]], [row["high"]], direction([row["low"]], [row["high"]]), size=38)
        ax.set_title(label, fontsize=10, loc="left", fontweight="semibold")
        ax.set_xticks([-0.2, 0, 0.2])
        ax.xaxis.set_major_formatter(PCT)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.tick_params(length=0)
    sizes = d.groupby("variant")["n"].max()
    axes[0].set_yticks(y, [f"{v} (n = {sizes[v]:,})" for v in order], fontsize=8.5)
    fig.text(0.68, 0.62 / 5.9, "Adjusted pay difference, 95% interval; grey when the interval includes zero", ha="center", fontsize=9, color=MUTED)
    finish(fig, "robustness", "AWS stays positive in every check and in every survey year alone",
           "The main survey result repeated with other outlier rules, periods and groups of people.",
           "Stack Overflow Developer Survey, data professionals.")


def main() -> None:
    for draw in (raw_vs_adjusted, survey_vs_ads, pay_vs_demand, countries, pay_levels, forecast, robustness):
        draw()
    print(f"7 charts written to {IMG}")


if __name__ == "__main__":
    main()
