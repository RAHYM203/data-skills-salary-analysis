-- A row in clean.worker_skill means that the person used the skill. No row can mean "not used" or
-- "not asked that year"; clean.skill_years tells the two apart.
CREATE OR REPLACE TABLE clean.skill_years AS
SELECT skill_id, survey_year, bool_or(option_text IS NOT NULL AND option_text <> '') AS asked
FROM map.survey_skill_options
GROUP BY ALL;

CREATE OR REPLACE TABLE clean.worker_skill AS
SELECT DISTINCT t.respondent_id, m.skill_id
FROM stg.worker_tool t
JOIN map.survey_skill_options m ON m.survey_year = t.survey_year AND m.option_text = t.tool;

ALTER TABLE clean.worker_skill ADD PRIMARY KEY (respondent_id, skill_id);
