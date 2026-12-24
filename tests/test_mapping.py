import csv

from skillpay.paths import MAPPING

YEARS = (2023, 2024, 2025, 2026)


def read(name):
    with open(MAPPING / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_every_mapped_column_exists(con):
    columns = {y: {r[0] for r in con.execute(f"SELECT column_name FROM (DESCRIBE raw.survey_{y})").fetchall()}
               for y in YEARS}
    for row in read("survey_columns.csv"):
        if row["column_name"] != "not asked":
            assert row["column_name"] in columns[int(row["survey_year"])], row


def test_every_skill_is_mapped_in_every_year():
    mapped = {(r["skill_id"], int(r["survey_year"])) for r in read("survey_skill_options.csv")}
    for skill in read("skills.csv"):
        for year in YEARS:
            assert (skill["skill_id"], year) in mapped, f"{skill['skill_id']} has no entry for {year}"


def test_every_option_text_occurs_in_its_column(con):
    """A renamed answer option would silently turn a skill into 'nobody uses it'."""
    for year in YEARS:
        rows = [r for r in read("survey_skill_options.csv")
                if int(r["survey_year"]) == year and r["survey_column"] != "not asked"]
        for column in {r["survey_column"] for r in rows}:
            found = {r[0] for r in con.execute(
                f"SELECT DISTINCT trim(u.t) FROM raw.survey_{year}, unnest(string_split({column}, ';')) AS u(t)"
            ).fetchall()}
            for row in rows:
                if row["survey_column"] == column:
                    assert row["option_text"] in found, row


def test_every_role_text_occurs(con):
    for row in read("survey_roles.csv"):
        n = con.execute("SELECT count(*) FROM stg.survey WHERE survey_year = ? AND role_raw = ?",
                        [int(row["survey_year"]), row["option_text"]]).fetchall()[0][0]
        assert n > 0, row


def test_every_survey_answer_is_mapped(con):
    """An unmapped answer would fall into "not stated" without any warning."""
    for question, column in (("education", "education_raw"), ("company_size", "company_size_raw"), ("work_setting", "work_setting_raw")):
        known = {r["answer"] for r in read("survey_answers.csv") if r["question"] == question}
        found = {r[0] for r in con.execute(f"SELECT DISTINCT {column} FROM stg.survey WHERE {column} IS NOT NULL").fetchall()}
        assert found == known, question


def test_ad_tokens_occur(con):
    found = {r[0] for r in con.execute("SELECT DISTINCT token FROM clean.ad_token").fetchall()}
    selected = {r[0] for r in con.execute("SELECT skill_id FROM clean.skill_selected").fetchall()}
    for skill in selected:
        tokens = {r["token"] for r in read("ad_skill_tokens.csv") if r["skill_id"] == skill}
        assert tokens & found, skill
