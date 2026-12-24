-- Every column is loaded as text, so type problems show up in the cleaning step.
-- raw_dir, snap_dir and map_dir are set by src/skillpay/build.py.
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS map;

CREATE OR REPLACE TABLE raw.survey_2023 AS
SELECT * FROM read_csv(getvariable('raw_dir') || '/survey_2023.csv', header = true, all_varchar = true,
                       quote = '"', escape = '"', nullstr = 'NA', max_line_size = 20000000, strict_mode = false);
CREATE OR REPLACE TABLE raw.survey_2024 AS
SELECT * FROM read_csv(getvariable('raw_dir') || '/survey_2024.csv', header = true, all_varchar = true,
                       quote = '"', escape = '"', nullstr = 'NA', max_line_size = 20000000, strict_mode = false);
CREATE OR REPLACE TABLE raw.survey_2025 AS
SELECT * FROM read_csv(getvariable('raw_dir') || '/survey_2025.csv', header = true, all_varchar = true,
                       quote = '"', escape = '"', nullstr = 'NA', max_line_size = 20000000, strict_mode = false);
CREATE OR REPLACE TABLE raw.survey_2026 AS
SELECT * FROM read_csv(getvariable('raw_dir') || '/survey_2026.csv', header = true, all_varchar = true,
                       quote = '"', escape = '"', nullstr = 'NA', max_line_size = 20000000, strict_mode = false);

CREATE OR REPLACE TABLE raw.ads AS
SELECT row_number() OVER () AS raw_row, *
FROM read_csv(getvariable('raw_dir') || '/data_jobs.csv', header = true, all_varchar = true);

CREATE OR REPLACE TABLE raw.indeed AS
SELECT * FROM read_csv(getvariable('raw_dir') || '/indeed_sector_*.csv', header = true, all_varchar = true, quote = '"');

-- The index as published a year earlier, to measure revisions.
CREATE OR REPLACE TABLE raw.indeed_2025 AS
SELECT * FROM read_csv(getvariable('raw_dir') || '/indeed_vintage2025_*.csv', header = true, all_varchar = true, quote = '"');

CREATE OR REPLACE TABLE raw.ppp AS
SELECT * FROM read_csv(getvariable('snap_dir') || '/worldbank_ppp.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE raw.cpi AS
SELECT * FROM read_csv(getvariable('snap_dir') || '/worldbank_cpi_monthly.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE raw.eurostat_oja1 AS
SELECT * FROM read_csv(getvariable('snap_dir') || '/eurostat_oja1.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE raw.eurostat_oja2 AS
SELECT * FROM read_csv(getvariable('snap_dir') || '/eurostat_oja2.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE raw.eurostat_ses AS
SELECT * FROM read_csv(getvariable('snap_dir') || '/eurostat_ses22_annual.csv', header = true, all_varchar = true);

CREATE OR REPLACE TABLE map.skills AS
SELECT * FROM read_csv(getvariable('map_dir') || '/skills.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE map.survey_skill_options AS
SELECT skill_id, survey_year::INT AS survey_year, survey_column, option_text
FROM read_csv(getvariable('map_dir') || '/survey_skill_options.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE map.ad_skill_tokens AS
SELECT * FROM read_csv(getvariable('map_dir') || '/ad_skill_tokens.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE map.survey_roles AS
SELECT survey_year::INT AS survey_year, option_text, role
FROM read_csv(getvariable('map_dir') || '/survey_roles.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE map.ad_roles AS
SELECT * FROM read_csv(getvariable('map_dir') || '/ad_roles.csv', header = true, all_varchar = true);
CREATE OR REPLACE TABLE map.countries AS
SELECT * FROM read_csv(getvariable('map_dir') || '/countries.csv', header = true, all_varchar = true);
