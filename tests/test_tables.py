import pytest

KEYS = {
    "stg.survey": "survey_year || '|' || response_id",
    "stg.worker": "respondent_id",
    "stg.ads": "raw_row",
    "clean.skill_years": "skill_id || '|' || survey_year",
    "clean.respondent": "respondent_id",
    "clean.respondent_skill": "respondent_id || '|' || skill_id",
    "clean.respondent_breadth": "respondent_id",
    "clean.ad": "ad_id",
    "clean.ad_skill": "ad_id || '|' || skill_id",
    "clean.ad_breadth": "ad_id",
    "clean.demand_week": "country_code || sector || week_start",
    "clean.skill_selected": "skill_id",
    "clean.ppp": "iso2 || survey_year",
    "clean.survey_rate": "currency || survey_year",
}


@pytest.mark.parametrize("table,key", KEYS.items())
def test_keys_are_unique(value, table, key):
    assert value(f"SELECT count(*) FROM {table}") == value(f"SELECT count(DISTINCT {key}) FROM {table}") > 0


def test_union_keeps_every_response(value):
    raw = sum(value(f"SELECT count(*) FROM raw.survey_{y}") for y in (2023, 2024, 2025, 2026))
    assert value("SELECT count(*) FROM stg.survey") == raw == 89184 + 65437 + 49191 + 30903


def test_worker_join_does_not_multiply_rows(value):
    assert value("SELECT count(*) FROM stg.worker") == value(
        "SELECT count(*) FROM stg.survey WHERE employment_raw LIKE '%Employed%' OR employment_raw LIKE '%self-employed%'")


def test_ad_cleaning_keeps_every_raw_ad_once(value):
    assert value("SELECT count(*) FROM stg.ads") == value("SELECT count(*) FROM raw.ads") == 785741


def test_skill_rows_belong_to_known_parents(value):
    assert value("SELECT count(*) FROM clean.respondent_skill ANTI JOIN clean.respondent_wide USING (respondent_id)") == 0
    assert value("SELECT count(*) FROM clean.ad_skill ANTI JOIN clean.ad USING (ad_id)") == 0


def test_no_skill_recorded_in_a_year_it_was_not_asked(value):
    assert value("""SELECT count(*) FROM clean.respondent_skill s JOIN clean.respondent_wide r USING (respondent_id)
                    JOIN clean.skill_years y ON y.skill_id = s.skill_id AND y.survey_year = r.survey_year
                    WHERE NOT y.asked""") == 0


def test_pay_is_in_range(value):
    assert value("SELECT count(*) FROM clean.respondent WHERE pay_usd_nominal NOT BETWEEN 1000 AND 1000000 OR pay_usd_nominal IS NULL") == 0
    assert value("""SELECT count(*) FROM clean.respondent JOIN clean.country_pay_centre USING (country)
                    WHERE pay_usd_2026 NOT BETWEEN median_pay / 8 AND median_pay * 8""") == 0


def test_no_ads_left_in_sudan_with_us_locations(value):
    assert value("SELECT count(*) FROM clean.ad WHERE country = 'Sudan'") == 0


def test_weeks_are_continuous(value):
    assert value("""SELECT max(gap) FROM (SELECT date_diff('day', lag(week_start) OVER (PARTITION BY country_code, sector
                    ORDER BY week_start), week_start) AS gap FROM clean.demand_week)""") == 7


def test_breadth_is_never_negative(value):
    assert value("SELECT min(other_tools) FROM clean.respondent_breadth") >= 0
    assert value("SELECT min(other_tools) FROM clean.ad_breadth") >= 0


def test_at_most_25_skills_and_rule_holds(value):
    assert value("SELECT count(*) FROM clean.skill_selected") <= 25
    assert value("SELECT min(ad_share) FROM clean.skill_selected") >= 0.01
