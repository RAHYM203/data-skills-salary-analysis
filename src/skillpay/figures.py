"""Draw the charts in docs/img from results/, each once for light and once for dark mode."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch

from .paths import FONTS, IMG
from .results import read

# Violet: higher pay. Gold: lower pay, or lower demand. Grey: no clear difference. Pale violet: the raw gap.
# docs/style.css uses the same colours.
LIGHT = {"card": "#ffffff", "ink": "#1e1a33", "soft": "#5e5878", "line": "#e4e0f2", "raw": "#dcd6f7", "demand": "#6d6789",
         "up": "#5b46d9", "down": "#c77700", "flat": "#8d89a0", "up_text": "#4d39c6", "down_text": "#965a00", "flat_text": "#5e5878"}
DARK = {"card": "#1d1a2b", "ink": "#f3f1fb", "soft": "#b0aac8", "line": "#352f50", "raw": "#3a3363", "demand": "#9d97b8",
        "up": "#8f7ff2", "down": "#c98516", "flat": "#8d89a0", "up_text": "#b3a7fa", "down_text": "#e8ab4c", "flat_text": "#b0aac8"}
WIDTH = 760     # drawing units; about the width of an image in a README
COUNTRY = {"US": "United States", "GB": "United Kingdom", "DE": "Germany", "CA": "Canada", "AU": "Australia"}

REGULAR, BOLD = (FontProperties(fname=str(FONTS / f"Inter-{name}.ttf")) for name in ("Regular", "SemiBold"))


def pct(value: float) -> str:
    whole = round(abs(value) * 100)
    return "0%" if whole == 0 else f"{'+' if value > 0 else '\u2212'}{whole}%"


def span(low: float, high: float) -> str:
    return f"{pct(low)} to {pct(high)}"


def tone(low: float, high: float) -> str:
    return "up" if low > 0 else "down" if high < 0 else "flat"


def short(label: str) -> str:
    return label.replace("Apache ", "").replace("Microsoft ", "")


class Canvas:
    """One axes over the whole picture, measured from the top left in units of 1/100 inch."""

    def __init__(self, height: int, colours: dict, width: int = WIDTH):
        self.colours = colours
        self.figure = plt.figure(figsize=(width / 100, height / 100))
        self.ax = self.figure.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
        self.ax.axis("off")
        self.ax.add_patch(FancyBboxPatch((1, 1), width - 2, height - 2, boxstyle="round,pad=0,rounding_size=20",
                                         facecolor=colours["card"], edgecolor=colours["line"], lw=1))

    def text(self, x, y, words, size=18, colour="ink", bold=False, align="left", anchor="baseline") -> None:
        self.ax.text(x, y, words, fontproperties=BOLD if bold else REGULAR, fontsize=size * 0.72, color=self.colours[colour], ha=align,
                     va=anchor, linespacing=1.12)

    def bar(self, start, end, y, height, colour) -> None:
        left, width = min(start, end), max(abs(end - start), 1.5)
        self.ax.add_patch(FancyBboxPatch((left, y - height / 2), width, height, facecolor=self.colours[colour], edgecolor="none",
                                         boxstyle=f"round,pad=0,rounding_size={min(4, width / 2)}"))

    def line(self, x, y, colour="soft", width=1.0, **style) -> None:
        self.ax.plot(x, y, color=self.colours[colour], lw=width, **style)

    def whisker(self, low, high, y, half=5) -> None:
        self.line([low, high], [y, y], "ink", 1.3)
        for x in (low, high):
            self.line([x, x], [y - half, y + half], "ink", 1.3)

    def title(self, words: str) -> None:
        self.text(28, 24, words, size=25, bold=True, anchor="top")

    def key(self, y: int, items: list[tuple[str, str]], x: float = 28, gap: float = 22) -> None:
        """Colour swatches with their meaning, on one line."""
        for colour, words in items:
            if colour == "range":
                self.whisker(x, x + 24, y - 6)
            else:
                self.bar(x, x + 24, y - 6, 13, colour)
            self.text(x + 32, y, words, size=16, colour="soft")
            box = self.ax.texts[-1].get_window_extent(self.figure.canvas.get_renderer())
            x = box.x1 / self.figure.dpi * 100 + gap

    def save(self, name: str) -> None:
        IMG.mkdir(parents=True, exist_ok=True)
        self.figure.savefig(IMG / f"{name}.png", dpi=200, transparent=True, metadata={"Software": None})
        plt.close(self.figure)


def pay_gap(colours: dict) -> Canvas:
    """The main chart: raw gap behind, gap among similar people in front."""
    d = read("survey_skill_gaps").set_index("skill_id")
    c = Canvas(640, colours)
    c.title(f"Snowflake's {d.loc['snowflake', 'raw_gap']:.0%} pay gap shrinks to {d.loc['snowflake', 'gap']:.0%}\nwhen similar people are compared")
    c.key(116, [("raw", "All users against all others"), ("up", "Similar people"), ("range", "Likely range")])
    scale = lambda v: 196 + v * 530
    c.text(582, 158, "Similar people", 15, "soft", align="right")
    c.text(596, 158, "Likely range", 15, "soft")
    y = 184
    axis = lambda top, bottom: c.line([scale(0)] * 2, [top, bottom], "soft", 1.2)
    for group in (["aws", "spark", "snowflake", "kubernetes", "bigquery", "databricks"], ["sql", "python", "r"]):
        if y > 200:
            axis(160, y - 20)
            c.text(28, y + 8, "Named in many ads, but no higher pay in this survey", 16, "soft", bold=True)
            y += 40
        for skill in group:
            r = d.loc[skill]
            kind = tone(r["low"], r["high"])
            c.text(28, y + 6, short(r["label"]), 19, bold=True)
            c.bar(scale(0), scale(r["raw_gap"]), y, 30, "raw")
            c.bar(scale(0), scale(r["gap"]), y, 18, kind)
            c.whisker(scale(r["low"]), scale(r["high"]), y)
            if r["raw_gap"] > r["high"]:
                c.text(scale(r["raw_gap"]) + 8, y + 6, pct(r["raw_gap"]), 17, "soft")
            c.text(582, y + 8, pct(r["gap"]), 23, f"{kind}_text", bold=True, align="right")
            c.text(596, y + 6, span(r["low"], r["high"]), 17, "soft")
            y += 43
    axis(y - 3 * 43 - 22, y - 18)
    c.text(scale(0), y + 2, "same pay", 15, "soft", align="center")
    return c


def pay_gap_phone(colours: dict) -> Canvas:
    """The main chart for narrow screens: the name and number of each skill sit above its bar."""
    d = read("survey_skill_gaps").set_index("skill_id")
    c = Canvas(720, colours, width=400)
    c.text(20, 22, f"Snowflake's {d.loc['snowflake', 'raw_gap']:.0%} pay gap\nshrinks to {d.loc['snowflake', 'gap']:.0%} when similar\npeople are compared", 25, bold=True, anchor="top")
    c.key(146, [("raw", "All users against all others")], x=20)
    c.key(170, [("up", "Similar people"), ("range", "Likely range")], x=20)
    scale = lambda v: 82 + v * 550
    for row, skill in enumerate(["aws", "spark", "snowflake", "kubernetes", "sql", "python", "r"]):
        y, r = 208 + row * 70, d.loc[skill]
        kind = tone(r["low"], r["high"])
        c.text(20, y, short(r["label"]), 18, bold=True)
        c.text(272, y, pct(r["gap"]), 21, f"{kind}_text", bold=True, align="right")
        c.text(282, y, span(r["low"], r["high"]), 15, "soft")
        c.bar(scale(0), scale(r["raw_gap"]), y + 25, 26, "raw")
        c.bar(scale(0), scale(r["gap"]), y + 25, 15, kind)
        c.whisker(scale(r["low"]), scale(r["high"]), y + 25)
        c.line([scale(0)] * 2, [y + 9, y + 41], "soft", 1.2)
        if r["raw_gap"] > r["high"]:
            c.text(scale(r["raw_gap"]) + 7, y + 31, pct(r["raw_gap"]), 15, "soft")
    c.text(scale(0), 688, "same pay", 14, "soft", align="center")
    return c


def survey_vs_ads(colours: dict) -> Canvas:
    d = read("source_comparison").set_index("skill_id")
    skills = ["aws", "spark", "snowflake", "bigquery", "databricks", "python", "sql", "r"]
    c = Canvas(560, colours)
    c.title("US job ads mostly point the same way,\nbut their gaps are much smaller")
    c.key(116, [("up", "Higher pay"), ("down", "Lower pay"), ("flat", "Not clear"), ("range", "Likely range")])
    panels = ((250, "survey", "What people say they earn"), (530, "ads", "What US employers offer"))
    for zero, prefix, name in panels:
        c.text(zero - 50, 160, name, 17, bold=True)
        for row, skill in enumerate(skills):
            y, r = 196 + row * 42, d.loc[skill]
            gap, low, high = (r[f"{prefix}_{k}"] for k in ("gap", "low", "high"))
            scale = lambda v: zero + v * 640
            kind = tone(low, high)
            c.bar(scale(0), scale(gap), y, 20, kind)
            c.whisker(scale(low), scale(high), y)
            c.text(zero + 178, y + 7, pct(gap), 19, f"{kind}_text", bold=True, align="right")
            if prefix == "survey":
                c.text(28, y + 6, short(r["label"]), 19, bold=True)
        c.line([zero] * 2, [174, 512], "soft", 1.2)
        c.text(zero, 532, "same pay", 15, "soft", align="center")
    return c


def demand_and_pay(colours: dict) -> Canvas:
    d = read("decision_guide").set_index("skill_id")
    skills = ["sql", "python", "aws", "spark", "r", "azure", "excel", "tableau", "snowflake"]
    c = Canvas(560, colours)
    c.title("SQL and Python lead the job ads,\nbut show no clear pay gap in the survey")
    c.text(150, 122, "Share of data-job ads", 17, bold=True)
    c.text(478, 122, "Pay gap, similar people", 17, bold=True)
    for row, skill in enumerate(skills):
        y, r = 156 + row * 41, d.loc[skill]
        c.text(28, y + 6, short(r["label"]), 19, bold=True)
        end = 150 + r["demand_share"] * 330
        c.bar(150, end, y, 22, "demand")
        c.text(end + 9, y + 7, f"{r['demand_share']:.0%}", 19)
        if pd.isna(r["gap"]):
            c.text(478, y + 6, "not in the survey", 17, "soft")
            continue
        kind, scale = tone(r["low"], r["high"]), lambda v: 552 + v * 640
        c.bar(scale(0), scale(r["gap"]), y, 20, kind)
        c.whisker(scale(r["low"]), scale(r["high"]), y)
        c.text(732, y + 7, pct(r["gap"]), 19, f"{kind}_text", bold=True, align="right")
    for bottom, top in ((134, 384), (462, 506)):       # the line stops where there is nothing to compare
        c.line([552] * 2, [bottom, top], "soft", 1.2)
    c.text(552, 526, "same pay", 15, "soft", align="center")
    return c


def aws_by_country(colours: dict) -> Canvas:
    d = read("skill_gaps_by_group").query("skill_id == 'aws' and role == 'all' and experience == 'all' and country != 'all'")
    alone = read("skill_gaps_single_country").query("skill_id == 'aws'").set_index("country")
    c = Canvas(690, colours)
    c.title("The AWS gap looks similar in 12 countries,\nbut only three can show it on their own data")
    c.text(214, 122, "Pay gap, similar people", 16, "soft")
    c.text(606, 122, "Alone?", 16, "soft")
    c.text(732, 122, "People", 16, "soft", align="right")
    scale = lambda v: 214 + v * 1050
    for row, r in enumerate(d.sort_values("country_n", ascending=False).itertuples()):
        y, own = 154 + row * 42, alone.loc[r.country]
        c.text(28, y + 6, r.country, 18, bold=True)
        c.bar(scale(0), scale(r.gap), y, 20, "up")
        c.whisker(scale(r.low), scale(r.high), y)
        c.text(584, y + 7, pct(r.gap), 21, "up_text", bold=True, align="right")
        answer = "no" if own["low"] <= 0 else "yes" if own["p_holm_countries"] < 0.05 else "weakly"
        c.text(606, y + 6, answer, 18, "soft" if answer == "no" else "ink", bold=answer != "no")
        c.text(732, y + 6, f"{r.country_n:,}", 15, "soft", align="right")
    c.line([scale(0)] * 2, [134, 634], "soft", 1.2)
    c.text(scale(0), 656, "same pay", 15, "soft", align="center")
    return c


def demand_trend(colours: dict) -> Canvas:
    weekly, trend, future = read("demand_index_weekly"), read("demand_trend").set_index("country"), read("forecast")
    weekly = weekly[(weekly["sector"] == "Data & Analytics") & (weekly["week_start"] >= "2023-01-01")]
    day = lambda column: pd.to_datetime(column).map(pd.Timestamp.toordinal).to_numpy()
    first, last = day(weekly["week_start"]).min(), day(future["week_start"]).max()
    c = Canvas(660, colours)
    c.title("Fewer data jobs are advertised than a year ago,\nexcept in the United States")
    for i, code in enumerate(["US", "GB", "DE", "CA", "AU"]):
        left, top = 28 + (i % 2) * 362, 150 + (i // 2) * 172
        t, h, f = trend.loc[code], weekly[weekly["country"] == code], future[future["country"] == code]
        kind = "flat" if t["direction_past_year"] == "about the same" else "down"
        c.text(left, top - 22, COUNTRY[code], 19, bold=True)
        c.text(left + 342, top - 22, f"{pct(t['change_52w'])} in a year", 18, f"{kind}_text", bold=True, align="right")
        x = lambda d: left + 34 + (day(d) - first) / (last - first) * 300
        y = lambda v: top + 104 - np.asarray(v) / 200 * 104
        for level in (0, 100, 200):
            c.line([left + 34, left + 342], [y(level)] * 2, "line", 1)
            c.text(left + 26, float(y(level)) + 5, str(level), 14, "soft", align="right")
        c.ax.fill_between(x(f["week_start"]), y(f["low95"]), y(f["high95"]), color=colours[kind], alpha=0.28, lw=0)
        c.line(x(h["week_start"]), y(h["index_value"]), kind, 2)
        for year in (2023, 2024, 2025, 2026):
            c.text(float(left + 34 + (pd.Timestamp(year, 1, 1).toordinal() - first) / (last - first) * 300), top + 124, str(year), 14, "soft")
    c.text(424, 494, "100 is the level of February 2020", 16, "soft")
    c.text(424, 520, "Line: job ads each week", 16, "soft")
    c.text(424, 546, "Shaded end: likely range of the", 16, "soft")
    c.text(424, 568, "next 12 weeks", 16, "soft")
    return c


def robustness(colours: dict) -> Canvas:
    checks, matched = read("robustness"), read("matched_gap").set_index("skill_id")
    rows = [("Main result", "Main result"), ("Median instead of average", "Median, not average"),
            ("Weighted by how likely people are to state pay", "Weighted for missing pay"), ("Full-time employees only", "Full-time staff only"),
            ("United States excluded", "Without the US"), ("2023 and 2024", "2023 and 2024 only"), ("2025 only", "2025 only"), ("2026 only", "2026 only"),
            ("Same people, with industry and manager controls", "Industry, manager added"), (None, "Matched groups, no model")]
    c = Canvas(643, colours)
    c.title("AWS stays clear in every check.\nSnowflake is not clear in 2025 or 2026 alone")
    for column, (skill, name) in enumerate((("aws", "AWS"), ("spark", "Spark"), ("snowflake", "Snowflake"))):
        zero = 272 + column * 162
        c.text(zero, 124, name, 18, bold=True)
        for i, (variant, words) in enumerate(rows):
            y = 156 + i * 43
            if column == 0:
                c.text(28, y + 6, words, 17, bold=variant == "Main result")
            r = matched.loc[skill] if variant is None else None
            if variant:
                found = checks[(checks["variant"] == variant) & (checks["skill_id"] == skill)]
                if found.empty:
                    c.text(zero + 8, y + 6, "not asked", 15, "soft")
                    continue
                r = found.iloc[0]
            scale, kind = (lambda v: zero + v * 300), tone(r["low"], r["high"])
            c.bar(scale(0), scale(r["gap"]), y, 20, kind)
            c.whisker(scale(r["low"]), scale(r["high"]), y)
            c.text(zero + 144, y + 6, pct(r["gap"]), 17, f"{kind}_text", bold=True, align="right")
        c.line([zero] * 2, [134, 571], "soft", 1.2)
        c.text(zero, 595, "same pay", 14, "soft", align="center")
    return c


CHARTS = (pay_gap, pay_gap_phone, survey_vs_ads, demand_and_pay, aws_by_country, demand_trend, robustness)


def main() -> None:
    for draw in CHARTS:
        draw(LIGHT).save(draw.__name__)
        draw(DARK).save(f"{draw.__name__}_dark")
    print(f"{len(CHARTS)} charts written to {IMG}, light and dark")


if __name__ == "__main__":
    main()
