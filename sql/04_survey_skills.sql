-- respondent_skill has a row only if the skill is used. Whether it was asked that year is in skill_years.
CREATE OR REPLACE TABLE clean.skill_years AS
SELECT skill_id, survey_year, bool_or(option_text IS NOT NULL AND option_text <> '') AS asked
FROM map.survey_skill_options GROUP BY ALL;

CREATE OR REPLACE TABLE clean.respondent_skill AS
WITH listed AS (
    SELECT DISTINCT w.respondent_id, w.survey_year, trim(u.option_text) AS option_text
    FROM stg.worker w JOIN clean.respondent_wide c USING (respondent_id),
         unnest(string_split(w.tools_text, ';')) AS u(option_text)
    WHERE trim(u.option_text) <> ''
)
SELECT DISTINCT l.respondent_id, m.skill_id
FROM listed l
JOIN map.survey_skill_options m ON m.survey_year = l.survey_year AND m.option_text = l.option_text;
