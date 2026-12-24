-- Load every source file as text, so that type problems show up in the cleaning step.
-- raw_dir, snap_dir and map_dir are set by src/skillpay/build.py.
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS map;

-- Survey files need their own settings: answers contain line breaks and stray quotes, and "NA" means no answer.
CREATE OR REPLACE MACRO raw.survey_file(survey_year) AS TABLE
SELECT * FROM read_csv(getvariable('raw_dir') || '/survey_' || survey_year || '.csv', header = true, all_varchar = true,
                       quote = '"', escape = '"', nullstr = 'NA', max_line_size = 20000000, strict_mode = false);
CREATE OR REPLACE MACRO raw.text_file(path) AS TABLE
SELECT * FROM read_csv(path, header = true, all_varchar = true, quote = '"');

CREATE OR REPLACE TABLE raw.survey_2023 AS FROM raw.survey_file(2023);
CREATE OR REPLACE TABLE raw.survey_2024 AS FROM raw.survey_file(2024);
CREATE OR REPLACE TABLE raw.survey_2025 AS FROM raw.survey_file(2025);
CREATE OR REPLACE TABLE raw.survey_2026 AS FROM raw.survey_file(2026);

CREATE OR REPLACE TABLE raw.ads AS
SELECT row_number() OVER () AS raw_row, * FROM raw.text_file(getvariable('raw_dir') || '/data_jobs.csv');

CREATE OR REPLACE TABLE raw.indeed AS FROM raw.text_file(getvariable('raw_dir') || '/indeed_sector_*.csv');
-- The index as published a year earlier, to measure revisions.
CREATE OR REPLACE TABLE raw.indeed_2025 AS FROM raw.text_file(getvariable('raw_dir') || '/indeed_vintage2025_*.csv');

CREATE OR REPLACE TABLE raw.ppp AS FROM raw.text_file(getvariable('snap_dir') || '/worldbank_ppp.csv');
CREATE OR REPLACE TABLE raw.cpi AS FROM raw.text_file(getvariable('snap_dir') || '/worldbank_cpi_monthly.csv');
CREATE OR REPLACE TABLE raw.eurostat_oja1 AS FROM raw.text_file(getvariable('snap_dir') || '/eurostat_oja1.csv');
CREATE OR REPLACE TABLE raw.eurostat_ses AS FROM raw.text_file(getvariable('snap_dir') || '/eurostat_ses22_annual.csv');

-- Mapping tables, written by hand and kept in mapping/.
CREATE OR REPLACE TABLE map.skills AS FROM raw.text_file(getvariable('map_dir') || '/skills.csv');
CREATE OR REPLACE TABLE map.countries AS FROM raw.text_file(getvariable('map_dir') || '/countries.csv');
CREATE OR REPLACE TABLE map.ad_roles AS FROM raw.text_file(getvariable('map_dir') || '/ad_roles.csv');
CREATE OR REPLACE TABLE map.ad_skill_tokens AS FROM raw.text_file(getvariable('map_dir') || '/ad_skill_tokens.csv');
CREATE OR REPLACE TABLE map.survey_answers AS FROM raw.text_file(getvariable('map_dir') || '/survey_answers.csv');
CREATE OR REPLACE TABLE map.survey_roles AS
SELECT survey_year::INT AS survey_year, option_text, role
FROM raw.text_file(getvariable('map_dir') || '/survey_roles.csv');
CREATE OR REPLACE TABLE map.survey_skill_options AS
SELECT skill_id, survey_year::INT AS survey_year, survey_column, option_text
FROM raw.text_file(getvariable('map_dir') || '/survey_skill_options.csv');
