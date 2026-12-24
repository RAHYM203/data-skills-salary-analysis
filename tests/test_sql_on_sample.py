"""Run every SQL file on a small made-up sample with known answers. Needs no download."""
import csv
import datetime as dt

import duckdb
import pytest

from skillpay.build import run_sql

SURVEY = ["ResponseId", "ConvertedCompYearly", "Country", "Currency", "Employment", "WorkExp", "EdLevel", "Education", "OrgSize",
          "RemoteWork", "WorkSetting", "Industry", "ICorPM", "DevType", "Role", "CompTotal", "Compensation", "YearsCodePro", "EmploymentAddl",
          "LanguageHaveWorkedWith", "LanguagesHaveWorkedWith", "DatabaseHaveWorkedWith", "DatabasesHaveWorkedWith",
          "PlatformHaveWorkedWith", "CloudPlatHaveWorkedWith", "ToolsTechHaveWorkedWith", "MiscTechHaveWorkedWith"]
ADS = ["job_title_short", "job_title", "job_location", "job_via", "job_schedule_type", "job_work_from_home", "search_location",
       "job_posted_date", "job_country", "salary_rate", "salary_year_avg", "salary_hour_avg", "company_name", "job_skills"]


def write(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def person(number, year, pay=100_000, **change):
    row = {"ResponseId": number, "ConvertedCompYearly": pay, "CompTotal": pay, "Compensation": pay, "Country": "United States of America",
           "Currency": "USD United States dollar", "Employment": "Employed, full-time" if year < 2025 else "Employed", "WorkExp": 6,
           "DevType": "Data or business analyst", "Role": "Data or business analyst",
           "LanguageHaveWorkedWith": "Python;SQL", "LanguagesHaveWorkedWith": "Python;SQL"}
    return {**row, **change}


def ad(number, **change):
    row = {"job_title_short": "Data Analyst", "job_title": f"Analyst {number}", "job_location": "Berlin, Germany", "job_via": "via LinkedIn",
           "job_schedule_type": "Full-time", "job_work_from_home": "False", "job_posted_date": "2023-05-01 10:00:00", "job_country": "Germany",
           "company_name": "Example", "job_skills": "['sql', 'python']"}
    return {**row, **change}


@pytest.fixture(scope="module")
def sample(tmp_path_factory):
    raw = tmp_path_factory.mktemp("raw")
    for year in (2023, 2024, 2025, 2026):
        people = [person(n, year) for n in range(1, 6)]
        if year == 2023:
            people += [person(6, year, pay=9_000), person(7, year, pay=500), person(8, year, pay=""), person(9, year, Employment="Retired"),
                       person(10, year, MiscTechHaveWorkedWith="Apache Spark")]
        if year == 2024:    # neither knows Python; the second has nobody comparable
            people += [person(6, year, pay=50_000, LanguageHaveWorkedWith="SQL"), person(7, year, pay=50_000, WorkExp=20, LanguageHaveWorkedWith="SQL")]
        write(raw / f"survey_{year}.csv", SURVEY, people)

    usa = {"job_country": "United States", "job_location": "Austin, TX"}
    ads = [ad(n) for n in range(300)] + [ad(n, job_location="Anywhere") for n in range(300, 400)]
    ads += [ad(400, **usa, job_title="Repeated", job_posted_date="2023-01-01 10:00:00"),
            ad(401, **usa, job_title="Repeated", job_posted_date="2023-02-01 10:00:00", salary_rate="year", salary_year_avg=90_000),
            ad(402, job_country="Sudan", job_location="Austin, TX"), ad(403, job_country="Sudan", job_location="Khartoum, Sudan"),
            ad(404, job_country="India", job_via="via Ai-Jobs.net", salary_rate="year", salary_year_avg=147_500), ad(405, **usa, job_skills="")]
    write(raw / "data_jobs.csv", ADS, ads)

    start = dt.date(2024, 1, 3)     # a Wednesday, so the first week is incomplete
    days = [{"date": start + dt.timedelta(d), "jobcountry": "US", "indeed_job_postings_index": 100 + d, "variable": "total postings",
             "display_name": "Data & Analytics"} for d in range(19)]
    for name in ("indeed_sector_US.csv", "indeed_vintage2025_US.csv"):
        write(raw / name, list(days[0]), days)

    con = duckdb.connect()
    run_sql(con, raw)
    yield lambda sql: con.execute(sql).fetchall()
    con.close()


def test_pay_rules_keep_only_plausible_pay(sample):
    kept = {r[0] for r in sample("SELECT respondent_id FROM clean.respondent WHERE survey_year = 2023")}
    assert kept == {f"2023-{n}" for n in (1, 2, 3, 4, 5, 10)}
    # 9,000 USD passes the absolute limits and fails only the country rule.
    assert sample("SELECT count(*) FROM clean.respondent_wide WHERE respondent_id = '2023-6'") == [(1,)]
    # No stated pay still counts as a worker; a retired person does not.
    assert sample("SELECT respondent_id FROM stg.worker WHERE respondent_id IN ('2023-8', '2023-9')") == [("2023-8",)]


def test_pay_is_moved_to_2026_prices(sample):
    factor = sample("SELECT to_2026 FROM clean.us_prices WHERE survey_year = 2023")[0][0]
    assert factor > 1
    assert sample("SELECT pay_usd_2026 FROM clean.respondent WHERE respondent_id = '2023-1'")[0][0] == pytest.approx(100_000 * factor)


def test_skills_are_read_only_in_years_they_were_asked(sample):
    assert sample("SELECT respondent_id FROM clean.worker_skill WHERE skill_id = 'spark'") == [("2023-10",)]
    assert sample("SELECT survey_year FROM clean.skill_years WHERE skill_id = 'spark' AND asked ORDER BY 1") == [(2023,), (2024,)]


def test_ads_are_repaired_and_repeats_removed(sample):
    assert sample("SELECT job_location, country FROM stg.ads WHERE country_raw = 'Sudan' ORDER BY 1") == [
        ("Austin, TX", "United States"), ("Khartoum, Sudan", "Sudan")]
    assert sample("SELECT pay_year, pay_from_repeat FROM clean.ad WHERE job_title = 'Repeated'") == [(90_000, True)]
    assert sample("SELECT country FROM clean.ad WHERE estimated_pay_site") == [("India",)]


def test_demand_leaves_unclear_places_out_of_country_rows(sample):
    rows = sample("SELECT country, ads, share FROM out.demand_by_skill WHERE role = 'all' AND skill_id = 'sql' ORDER BY 1")
    assert rows == [("All countries", 404, 1.0), ("Germany", 300, 1.0)]     # 405 distinct ads, one without skills


def test_weekly_index_uses_full_weeks_only(sample):
    assert sample("SELECT week_start, index_value FROM clean.demand_week ORDER BY 1") == [
        (dt.date(2024, 1, 8), 108.0), (dt.date(2024, 1, 15), 115.0)]


def test_matched_groups_compare_only_inside_a_group(sample):
    """Five Python users earn 100,000 and one other person with the same experience earns 50,000."""
    assert sample("SELECT groups, users, others, round(gap, 6) FROM out.matched_gap WHERE skill_id = 'python'") == [(1, 5, 1, 1.0)]
