"""Conclusions written as sentences in the documents, checked against results/."""
import json

import pandas as pd
import pytest

from skillpay.decide import LEARN, SOME, classify
from skillpay.models import compare_sources
from skillpay.paths import DOCS, RESULTS
from skillpay.results import read


def test_aws_spark_snowflake_are_best_supported_and_cannot_be_ranked():
    guide = read("decision_guide")
    assert set(guide.loc[guide["decision"] == LEARN, "skill_id"]) == {"aws", "spark", "snowflake"}
    pairs = read("top_skill_differences")
    assert ((pairs["low"] < 0) & (pairs["high"] > 0)).all()


def test_aws_holds_in_12_countries_and_alone_only_in_three():
    g = read("skill_gaps_by_group")
    g = g[(g["skill_id"] == "aws") & (g["role"] == "all") & (g["experience"] == "all") & (g["country"] != "all")]
    assert len(g) == 12 and (g["low"] > 0).all()
    assert g.loc[g["gap"].idxmin(), "country"] == "Italy" and g.loc[g["gap"].idxmax(), "country"] == "Poland"
    alone = read("skill_gaps_single_country").query("skill_id == 'aws'")
    assert set(alone.loc[alone["low"] > 0, "country"]) == {"Germany", "United Kingdom", "United States"}
    assert set(alone.loc[alone["p_holm_countries"] < 0.05, "country"]) == {"United States"}


def test_four_skills_confirmed_higher_and_r_lower():
    s = read("source_comparison").set_index("skill_id")["verdict"]
    assert set(s[s == "confirmed higher"].index) == {"aws", "spark", "snowflake", "bigquery"}
    assert set(s[s == "confirmed lower"].index) == {"r"}
    assert set(s[s == "sources disagree"].index) == {"databricks"}


def test_which_ad_gaps_survive_stricter_checks():
    main = read("ad_skill_gaps").set_index("skill_id")
    assert [s for s in ("aws", "spark", "snowflake", "bigquery") if main.loc[s, "p_holm"] < 0.05] == ["spark"]
    v = read("ad_gap_variants")
    company = v[v["variant"].str.contains("same company")].set_index("skill_id")
    assert [s for s in ("aws", "spark", "snowflake", "bigquery") if company.loc[s, "low"] > 0] == ["aws"]
    analyst = v[v["variant"].str.contains("analyst")].set_index("skill_id")
    assert (analyst.loc[["python", "sql", "tableau"], "low"] > 0).all() and analyst.loc["aws", "low"] < 0
    hourly = v[v["variant"].str.contains("hourly")].set_index("skill_id")
    once = v[v["variant"].str.contains("one ad per company")].set_index("skill_id")
    assert once.loc["aws", "low"] < 0 < once.loc[["spark", "snowflake", "bigquery"], "low"].min()
    several = v[v["variant"].str.contains("two or more ads")].set_index("skill_id")
    assert several.loc[["aws", "snowflake"], "low"].max() < 0 < several.loc["spark", "low"]
    assert hourly.loc["aws", "low"] < 0 and hourly.loc["bigquery", "low"] < 0 < hourly.loc["spark", "low"]


def test_ads_for_engineers_alone_show_no_clear_aws_gap():
    v = read("ad_gap_variants")
    row = v[v["variant"].str.contains("engineer") & (v["skill_id"] == "aws")].iloc[0]
    assert row["low"] < 0 < row["high"]


def test_aws_users_hide_pay_less_often():
    d = read("audit_pay_missing_by_aws")
    assert len(d) == 4 and (d["users_without_pay"] < d["others_without_pay"]).all()


def test_gaps_for_analysts_alone():
    d = read("skill_gaps_single_role").set_index(["role", "skill_id"])
    assert d.loc[("analyst", "aws"), "low"] < 0 < d.loc[("analyst", "aws"), "high"]
    assert d.loc[("analyst", "spark"), "low"] < 0 < d.loc[("analyst", "spark"), "high"]
    clear_skills = d.loc["analyst"].query("low > 0 and skill_id in ['aws', 'spark', 'snowflake', 'bigquery', 'kubernetes']")
    assert set(clear_skills.index) == {"snowflake", "bigquery"}
    assert set(clear_skills.index[clear_skills["p_holm"] < 0.05]) == {"bigquery"}


def test_which_robustness_checks_are_unclear():
    d = read("robustness")
    d["clear"] = (d["low"] > 0) | (d["high"] < 0)
    unclear = {s: set(d.loc[(d["skill_id"] == s) & ~d["clear"], "variant"]) for s in ("aws", "spark", "snowflake", "bigquery", "kubernetes", "r")}
    assert unclear["aws"] == set() and unclear["spark"] == set()
    assert unclear["snowflake"] == {"2025 only", "2026 only"}
    assert unclear["bigquery"] == {"Full-time employees only", "2024 only", "2026 only"}
    assert unclear["kubernetes"] == {"2026 only"}
    assert unclear["r"] == {"2023 only", "2026 only"}


def test_country_specific_pay_levels_do_not_change_the_result():
    d = read("robustness").set_index(["variant", "skill_id"])
    for name in ("Own pay level for each country and year", "Own pay level for each country and role", "Errors grouped by country"):
        for skill in ("aws", "spark", "snowflake"):
            assert d.loc[(name, skill), "low"] > 0.05 and abs(d.loc[(name, skill), "gap"] - d.loc[("Main result", skill), "gap"]) < 0.005


def test_only_spark_of_the_three_survives_the_correction_in_ads():
    ads = read("ad_skill_gaps").set_index("skill_id")["p_holm"]
    assert ads["spark"] < 0.05 < min(ads["aws"], ads["snowflake"])


def test_offer_example_compares_us_engineers_with_us_engineers():
    row = read("offer_example").iloc[0]
    assert row["raw_gap_us_engineers"] < row["raw_gap_us"] < 0.2          # far below the worldwide raw gap
    assert 0 < row["ads_usd_low"] and row["ads_usd_high"] < row["raw_usd"]


def test_matched_groups_and_median_agree_on_the_direction():
    matched = read("matched_gap").set_index("skill_id")
    assert (matched.loc[["aws", "spark", "snowflake"], "low"] > 0.10).all() and matched.loc["r", "high"] < 0
    checks = read("robustness")
    for name in ("Median instead of average", "Weighted by how likely people are to state pay"):
        row = checks[checks["variant"] == name].set_index("skill_id")
        assert (row.loc[["aws", "spark", "snowflake"], "low"] > 0.03).all()


def test_role_advice():
    """Engineers and scientists show the AWS gap on their own answers. Only scientist ads confirm it."""
    d = read("skill_gaps_single_role").set_index(["role", "skill_id"])
    assert d.loc[("engineer", "aws"), "p_holm"] < 0.05 and d.loc[("engineer", "spark"), "p_holm"] < 0.05
    assert d.loc[("scientist", "aws"), "p_holm"] < 0.05
    v = read("ad_gap_variants").set_index(["variant", "skill_id"])
    assert v.loc[("US; scientist ads only", "aws"), "low"] > 0 > v.loc[("US; engineer ads only", "spark"), "low"]


def test_every_page_gives_the_same_advice_per_role():
    advice = read("role_advice").query("suggested").groupby("role")["label"].agg(list).to_dict()
    assert advice == {"engineer": ["AWS", "Apache Spark", "Snowflake"], "scientist": ["AWS", "Apache Spark"]}        # nothing for analysts
    text = {name: (DOCS.parent / name).read_text(encoding="utf-8") for name in ("README.md", "docs/executive_memo.md", "docs/decision_guide.md")}
    order = [text["README.md"].index(row) for row in ("| Data engineer | AWS |", "| | or Spark |", "| | then Snowflake |", "| Data scientist or ML engineer | AWS |",
                                                      "| Data analyst | SQL and Python |")]
    assert order == sorted(order)
    assert "Data engineers and data scientists who know SQL and Python should look at AWS or Spark next" in text["docs/executive_memo.md"]
    assert "Engineers: AWS or Spark, then Snowflake. Data scientists and ML engineers: AWS or Spark. Analysts: no such tool." in text["docs/decision_guide.md"]
    examples = json.loads((RESULTS / "worked_examples.json").read_text(encoding="utf-8"))
    assert [[tool["skill_id"] for tool in e["paying"]] for e in examples] == [[], ["aws", "spark"], ["aws", "spark"]]


def test_other_cutoffs_quoted_in_the_readme():
    tools = read("role_advice_by_cutoff").set_index(["role", "cutoff"])["tools"].fillna("")
    assert all({"AWS", "Apache Spark"} <= set(tools["engineer", cutoff].split("; ")) for cutoff in (0.05, 0.10, 0.15, 0.20, 0.25))
    assert "Snowflake" in tools["engineer", 0.15] and "Snowflake" not in tools["engineer", 0.20]
    assert (tools["scientist", 0.20], tools["scientist", 0.25]) == ("Apache Spark", "")


def test_support_column_of_the_readme():
    survey, ads = read("skill_gaps_single_role").set_index(["role", "skill_id"])["low"] > 0, read("ad_gap_variants").set_index(["variant", "skill_id"])["low"] > 0
    clear = lambda role, skill: (survey[role, skill], ads[f"US; {role} ads only", skill])
    assert [clear("engineer", s) for s in ("aws", "spark", "snowflake")] == [(True, False), (True, False), (True, True)]
    assert [clear("scientist", s) for s in ("aws", "spark")] == [(True, True), (False, True)]
    assert [clear("analyst", s) for s in ("sql", "python")] == [(False, True)] * 2


def test_gaps_do_not_differ_clearly_between_roles():
    d = read("role_differences")
    assert len(d) == 15 and (d["p_holm"] > 0.05).all()
    clear_before = d[(d["low"] > 0) | (d["high"] < 0)]
    assert clear_before[["skill_id", "first", "second"]].values.tolist() == [["bigquery", "engineer", "analyst"]]


def test_python_leads_the_ads_but_not_the_survey():
    ads, survey = read("ad_skill_gaps").set_index("skill_id"), read("survey_skill_gaps").set_index("skill_id")
    assert ads["gap"].idxmax() == "python" and len(ads) == 25
    assert survey.loc["python", "low"] < 0 < survey.loc["python", "high"]
    both = read("source_comparison").set_index("skill_id").loc["python"]
    assert both["survey_us_low"] < both["ads_low"] < both["ads_gap"] < both["survey_us_high"]     # US respondents cannot rule the ad figure out


def test_agreement_of_the_sources_is_borderline():
    assert 0.04 < read("confirmation_rule")["chance_of_as_many"].iloc[0] < 0.06


def test_only_sudan_is_a_wrong_country():
    d = read("audit_ads_place_check").set_index("filed_under").drop("United States")
    assert d.loc["Sudan", "names_this_country"] == 0 and (d.drop("Sudan")["names_us_place"] <= 2).all()
    assert (d["names_us_place"] + d["names_no_place"])["Sudan"] == d.loc["Sudan", "ads"]


def test_demand_direction_and_published_models():
    t = read("demand_trend").set_index("country")
    assert t["direction_past_year"].to_dict() == {"AU": "lower", "CA": "slightly lower", "DE": "lower", "GB": "slightly lower", "US": "about the same"}
    assert set(t["published_model"]) == {"no change"}
    tests = read("forecast_backtest")
    chosen = tests[tests["chosen"]].set_index("country")
    assert (chosen["model"] == "recent trend").all() and (chosen["change_after"] > 0.10).all()


def test_no_published_number_is_infinite():
    for path in RESULTS.glob("*.csv"):
        numbers = pd.read_csv(path).select_dtypes("number")
        assert not numbers.isin([float("inf"), float("-inf")]).any().any(), path.name


def test_low_analyst_demand_in_four_countries():
    d = read("demand_by_skill")
    d = d[(d["role"] == "analyst") & d["skill_id"].isin(["aws", "spark", "snowflake"]) & d["country"].isin(["France", "Italy", "Netherlands", "United Kingdom"])]
    assert len(d) == 12 and (d["share"] < 0.05).all()


def test_dashboard_quotes_the_us_ads_range():
    main = read("ad_skill_gaps").set_index("skill_id")["gap"]
    assert "US job ads show a smaller gap, about 2% to 3%" in (DOCS / "index.html").read_text(encoding="utf-8")
    assert {round(main[s] * 100) for s in ("aws", "spark", "snowflake")} == {2, 3}
    assert {round(read("survey_skill_gaps").set_index("skill_id")["gap"][s] * 100) for s in ("aws", "spark", "snowflake")} == {10, 11}


def source_row(**change):
    base = {"skill_id": "x", "label": "X", "skill_group": "g", "in_survey": True, "survey_share": .3, "ad_share": .2, "verdict": "confirmed higher",
            "survey_gap": .10, "survey_low": .06, "survey_high": .14, "survey_users": 500, "survey_n": 5000, "survey_p_holm": .001,
            "ads_gap": .03, "ads_low": .01, "ads_high": .05, "ads_users": 500, "ads_n": 9000}
    return pd.DataFrame([{**base, **change}])


@pytest.mark.parametrize("change, expected", [
    ({}, LEARN),
    ({"survey_p_holm": 0.2, "ad_share": 0.01}, "No clear answer on pay"),
    ({"verdict": "sources disagree"}, "No clear answer on pay"),
    ({"verdict": "no clear gap in either", "survey_gap": .01, "survey_low": -.02, "survey_high": .04}, "Common requirement, no large pay advantage"),
    ({"verdict": "no clear gap in either", "survey_gap": .01, "survey_low": -.02, "survey_high": .04, "ad_share": .05}, "No large pay advantage, less often required"),
])
def test_decision_rule(change, expected):
    cells = pd.DataFrame(columns=["country", "role", "experience", "skill_id", "enough", "low", "gap"]).astype({"enough": bool})
    demand = pd.DataFrame(columns=["country", "role", "skill_id", "share"])
    assert classify(source_row(**change), cells, demand).iloc[0]["decision"] == expected


def test_supported_class_needs_a_country():
    cells = pd.DataFrame([{"country": "Spain", "role": "all", "experience": "all", "skill_id": "x", "enough": True, "low": .01, "gap": .08}])
    demand = pd.DataFrame([{"country": "Spain", "role": "all", "skill_id": "x", "share": .06}])
    assert classify(source_row(verdict="one source only"), cells, demand).iloc[0]["decision"] == SOME


def test_verdict_rule():
    skills = pd.DataFrame([{"skill_id": s, "label": s, "skill_group": "g", "in_survey": True, "survey_share": .1, "ad_share": .1} for s in "abcd"])
    def gaps(values):
        return pd.DataFrame([{"skill_id": s, "gap": g, "low": g - .02, "high": g + .02, "users": 1, "n": 2, "p_holm": 1} for s, g in zip("abcd", values)])
    out = compare_sources(gaps([.1, -.1, .1, .01]), gaps([.1, -.1, .1, .01]), gaps([.1, -.1, -.1, .01]), skills)
    assert out["verdict"].tolist() == ["confirmed higher", "confirmed lower", "sources disagree", "no clear gap in either"]
