-- Data quality checks, exported to results/audit_*.csv.
CREATE SCHEMA IF NOT EXISTS audit;

-- Every source with its size, period and licence.
CREATE OR REPLACE TABLE audit.sources AS
WITH survey AS (
    SELECT survey_year AS position, 'Stack Overflow Developer Survey ' || survey_year AS source, 'survey answers' AS one_row_per,
           count(*) AS rows, survey_year::VARCHAR AS first, survey_year::VARCHAR AS last, 'ODbL 1.0' AS licence
    FROM stg.survey GROUP BY survey_year
)
FROM survey
UNION ALL SELECT 3001, 'data_jobs, job ads collected by Luke Barousse', 'job ads', count(*), min(posted_at)::DATE::VARCHAR, max(posted_at)::DATE::VARCHAR, 'Apache-2.0' FROM stg.ads
UNION ALL SELECT 3002, 'Indeed Hiring Lab job postings index, December 2026', 'daily index values', count(*), min(date), max(date), 'CC BY 4.0' FROM raw.indeed
UNION ALL SELECT 3003, 'Indeed Hiring Lab, the same index one year earlier', 'daily index values', count(*), min(date), max(date), 'CC BY 4.0' FROM raw.indeed_2025
UNION ALL SELECT 3004, 'World Bank purchasing power parities', 'yearly factors', count(*), min(period), max(period), 'CC BY 4.0' FROM raw.ppp
UNION ALL SELECT 3005, 'World Bank consumer prices', 'monthly price index values', count(*), min(period), max(period), 'CC BY 4.0' FROM raw.cpi
UNION ALL SELECT 3006, 'Eurostat online job ads for ICT specialists', 'quarterly values', count(*), min(TIME_PERIOD), max(TIME_PERIOD), 'CC BY 4.0' FROM raw.eurostat_oja1
UNION ALL SELECT 3007, 'Eurostat Structure of Earnings Survey 2022', 'yearly earnings values', count(*), min(TIME_PERIOD), max(TIME_PERIOD), 'CC BY 4.0' FROM raw.eurostat_ses;

-- How many data-role responses remain after each step.
CREATE OR REPLACE TABLE audit.survey_funnel AS
WITH all_data AS (
    SELECT s.survey_year, s.survey_year || '-' || s.response_id AS respondent_id
    FROM stg.survey s JOIN map.survey_roles r ON r.survey_year = s.survey_year AND r.option_text = s.role_raw
), flags AS (
    SELECT a.survey_year, w.respondent_id IS NOT NULL AS works, w.pay_usd_nominal IS NOT NULL AS has_pay,
           w.pay_usd_nominal BETWEEN 1000 AND 1000000 AS in_absolute,
           w.pay_usd_2026 BETWEEN m.median_pay / 8 AND m.median_pay * 8 AS in_country,
           c.respondent_id IS NOT NULL AS usable
    FROM all_data a LEFT JOIN stg.worker w USING (respondent_id)
    LEFT JOIN clean.country_pay_centre m USING (country)
    LEFT JOIN clean.respondent c USING (respondent_id)
)
SELECT survey_year,
       (SELECT count(*) FROM stg.survey s WHERE s.survey_year = f.survey_year) AS all_responses,
       count(*) AS data_roles, count(*) FILTER (works) AS working,
       count(*) FILTER (works AND has_pay) AS states_pay,
       count(*) FILTER (works AND in_absolute) AS pay_1k_to_1m,
       count(*) FILTER (works AND in_absolute AND in_country) AS pay_within_factor_8,
       count(*) FILTER (usable) AS usable
FROM flags f GROUP BY survey_year ORDER BY survey_year;

CREATE OR REPLACE TABLE audit.pay_missing_by_role_year AS
SELECT survey_year, coalesce(data_role, 'other roles') AS role, count(*) AS workers,
       round(avg((pay_usd_nominal IS NULL)::INT), 4) AS share_without_pay
FROM stg.worker GROUP BY ALL ORDER BY 1, 2;

CREATE OR REPLACE TABLE audit.pay_missing_by_country AS
SELECT coalesce(country, 'Country not stated') AS country, count(*) AS data_role_workers,
       round(avg((pay_usd_nominal IS NULL)::INT), 4) AS share_without_pay
FROM stg.worker WHERE is_data_role GROUP BY 1 HAVING count(*) >= 100 ORDER BY 2 DESC;

CREATE OR REPLACE TABLE audit.pay_extremes AS
SELECT w.survey_year, count(*) AS workers_with_pay,
       count(*) FILTER (pay_usd_nominal < 1000) AS under_1k,
       count(*) FILTER (pay_usd_nominal > 1000000) AS over_1m,
       count(*) FILTER (pay_usd_nominal BETWEEN 1000 AND 1000000 AND pay_usd_2026 < median_pay / 8) AS below_country_eighth,
       count(*) FILTER (pay_usd_nominal BETWEEN 1000 AND 1000000 AND pay_usd_2026 > median_pay * 8) AS above_country_eightfold
FROM stg.worker w JOIN clean.country_pay_centre m USING (country)
WHERE pay_usd_nominal IS NOT NULL GROUP BY 1 ORDER BY 1;

CREATE OR REPLACE TABLE audit.currency AS
SELECT survey_year, count(*) AS data_role_respondents,
       count(*) FILTER (pay_currency <> country_currency) AS paid_in_other_currency,
       count(*) FILTER (pay_ppp_2026 IS NULL) AS no_purchasing_power_figure
FROM clean.respondent WHERE is_data_role GROUP BY 1 ORDER BY 1;

-- Pay disclosure in job ads, and how much of it comes from Ai-Jobs.net.
CREATE OR REPLACE TABLE audit.ads_pay_by_country AS
SELECT country, count(*) AS ads, count(*) FILTER (salary_rate IS NOT NULL) AS with_pay,
       round(avg((salary_rate IS NOT NULL)::INT), 4) AS share_with_pay,
       count(pay_year) AS yearly_pay, count(pay_hour) AS hourly_pay,
       count(pay_year) FILTER (estimated_pay_site) AS yearly_pay_from_ai_jobs,
       count(pay_year) FILTER (NOT estimated_pay_site) AS yearly_pay_other_sites
FROM stg.ads GROUP BY 1 HAVING count(*) >= 2000 ORDER BY ads DESC;

CREATE OR REPLACE TABLE audit.ads_estimated_pay AS
WITH paid AS (
    SELECT CASE WHEN country = 'United States' THEN 'United States' ELSE 'All other countries' END AS area,
           estimated_pay_site, pay_year FROM stg.ads WHERE pay_year IS NOT NULL
), counted AS (
    SELECT area, estimated_pay_site, pay_year, count(*) AS n FROM paid GROUP BY ALL
), top AS (
    SELECT *, row_number() OVER (PARTITION BY area, estimated_pay_site ORDER BY n DESC) AS k FROM counted
)
SELECT area, estimated_pay_site, sum(n) AS ads_with_yearly_pay, count(*) AS distinct_pay_values,
       round(sum(n) FILTER (k <= 10) / sum(n), 3) AS share_in_10_most_common_values
FROM top GROUP BY ALL ORDER BY 1, 2;

-- Does the place named in an ad fit the country it is filed under? Only "Sudan" does not.
CREATE OR REPLACE TABLE audit.ads_place_check AS
WITH place AS (
    SELECT country_raw, location_unclear,
           NOT location_unclear AND (place_tail ILIKE '%' || country_raw || '%' OR (country_raw = 'United Kingdom' AND place_tail = 'UK')) AS names_country,
           NOT location_unclear AND (us_state IS NOT NULL OR place_tail IN ('United States', 'Amerika Serikat',
               'Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 'Connecticut', 'Delaware', 'Florida', 'Georgia',
               'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa', 'Kansas', 'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts',
               'Michigan', 'Minnesota', 'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 'New Hampshire', 'New Jersey',
               'New Mexico', 'New York', 'North Carolina', 'North Dakota', 'Ohio', 'Oklahoma', 'Oregon', 'Pennsylvania', 'Rhode Island',
               'South Carolina', 'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 'West Virginia',
               'Wisconsin', 'Wyoming')) AS names_us
    FROM stg.ads
)
SELECT country_raw AS filed_under, count(*) AS ads, count(*) FILTER (names_us) AS names_us_place,
       count(*) FILTER (names_country OR (names_us AND country_raw = 'United States')) AS names_this_country, count(*) FILTER (location_unclear) AS names_no_place
FROM place GROUP BY 1 HAVING count(*) >= 10000 ORDER BY ads DESC;

CREATE OR REPLACE TABLE audit.ads_overview AS
SELECT 'All ads' AS item, count(*) AS n FROM stg.ads
UNION ALL SELECT 'Filed under Sudan', count(*) FROM stg.ads WHERE country_raw = 'Sudan'
UNION ALL SELECT 'Filed under Sudan, moved to United States', count(*) FROM stg.ads WHERE country_raw = 'Sudan' AND country = 'United States'
UNION ALL SELECT 'No skills listed', count(*) FROM stg.ads WHERE job_skills IS NULL
UNION ALL SELECT 'Location is "Anywhere" or empty', count(*) FROM stg.ads WHERE location_unclear
UNION ALL SELECT 'Yearly pay stated', count(*) FROM stg.ads WHERE pay_year IS NOT NULL
UNION ALL SELECT 'Hourly pay stated', count(*) FROM stg.ads WHERE pay_hour IS NOT NULL
UNION ALL SELECT 'Daily, weekly or monthly rate only', count(*) FROM stg.ads WHERE salary_rate IN ('day', 'week', 'month')
UNION ALL SELECT 'Outside the three data roles', count(*) FROM stg.ads WHERE job_title_short NOT IN (SELECT job_title_short FROM map.ad_roles)
UNION ALL SELECT 'Repeated ads removed (data roles)',
    (SELECT count(*) FROM stg.ads JOIN map.ad_roles USING (job_title_short)) - (SELECT count(*) FROM clean.ad)
UNION ALL SELECT 'Clean ads, data roles', count(*) FROM clean.ad
UNION ALL SELECT 'Clean US ads with yearly pay, employer figure', count(*) FROM clean.ad
          WHERE country = 'United States' AND pay_year IS NOT NULL AND NOT estimated_pay_site
UNION ALL SELECT 'Clean US ads with yearly pay; employer figure; skills listed', count(*) FROM clean.ad
          WHERE country = 'United States' AND pay_year IS NOT NULL AND NOT estimated_pay_site AND has_skills;

-- Demand index: gaps, largest weekly move and size of one year of revisions.
CREATE OR REPLACE TABLE audit.demand_series AS
WITH now_day AS (
    SELECT *, day - lag(day) OVER (PARTITION BY country_code, sector ORDER BY day) AS step
    FROM clean.demand_day WHERE variable = 'total postings'
), week AS (
    SELECT country_code, sector,
           abs(ln(index_value / lag(index_value) OVER (PARTITION BY country_code, sector ORDER BY week_start))) AS move
    FROM clean.demand_week
), largest AS (
    SELECT country_code, sector, round(max(move), 3) AS largest_weekly_log_move FROM week GROUP BY ALL
), old AS (
    SELECT jobcountry AS country_code, date::DATE AS day, display_name AS sector, indeed_job_postings_index::DOUBLE AS old_value
    FROM raw.indeed_2025 WHERE variable = 'total postings'
)
SELECT n.country_code, n.sector, min(n.day) AS first_day, max(n.day) AS last_day, count(*) AS days,
       count(*) FILTER (n.step > 1) AS gaps,
       any_value(l.largest_weekly_log_move) AS largest_weekly_log_move,
       round(avg(abs(n.index_value - o.old_value)), 2) AS mean_revision_points,
       round(max(abs(n.index_value - o.old_value)), 2) AS largest_revision_points
FROM now_day n JOIN largest l USING (country_code, sector)
LEFT JOIN old o ON o.country_code = n.country_code AND o.day = n.day AND o.sector = n.sector
GROUP BY ALL ORDER BY 2, 1;

CREATE OR REPLACE TABLE audit.ads_pay_outside_us AS
SELECT 'Outside the United States' AS area, count(pay_year) AS yearly_pay,
       count(pay_year) FILTER (estimated_pay_site) AS from_ai_jobs,
       round(count(pay_year) FILTER (estimated_pay_site) / count(pay_year)::DOUBLE, 4) AS share_from_ai_jobs
FROM stg.ads WHERE country <> 'United States';

-- The same dollar amount in many countries is a sign of a calculated figure.
CREATE OR REPLACE TABLE audit.ads_repeated_values AS
SELECT pay_year, count(*) AS ads, count(DISTINCT country) AS countries
FROM stg.ads WHERE pay_year IS NOT NULL AND estimated_pay_site AND country <> 'United States'
GROUP BY 1 ORDER BY ads DESC, pay_year LIMIT 10;

-- Share without pay among AWS users and others. Data roles, tool questions answered.
CREATE OR REPLACE TABLE audit.pay_missing_by_aws AS
SELECT w.survey_year, count(*) AS people,
       round(avg((pay_usd_nominal IS NULL)::INT) FILTER (s.respondent_id IS NOT NULL), 4) AS users_without_pay,
       round(avg((pay_usd_nominal IS NULL)::INT) FILTER (s.respondent_id IS NULL), 4) AS others_without_pay
FROM stg.worker w LEFT JOIN clean.worker_skill s ON s.respondent_id = w.respondent_id AND s.skill_id = 'aws'
WHERE w.is_data_role AND w.answered_tools
GROUP BY 1;

-- What one row is in each main table; shown in docs/method.md.
CREATE OR REPLACE TABLE audit.model_tables AS
SELECT 1 AS position, 'stg.survey' AS table_name, 'survey answer, all roles and years' AS one_row_per, 'survey_year, response_id' AS key, count(*) AS rows FROM stg.survey
UNION ALL SELECT 2, 'stg.worker', 'person who works for pay, any role', 'respondent_id', count(*) FROM stg.worker
UNION ALL SELECT 3, 'clean.respondent', 'worker with usable pay, experience and tools', 'respondent_id', count(*) FROM clean.respondent
UNION ALL SELECT 4, 'clean.worker_skill', 'worker and skill used', 'respondent_id, skill_id', count(*) FROM clean.worker_skill
UNION ALL SELECT 5, 'clean.skill_years', 'skill and survey year, with a flag if it was asked', 'skill_id, survey_year', count(*) FROM clean.skill_years
UNION ALL SELECT 6, 'stg.ads', 'job ad as published, country repaired', 'raw_row', count(*) FROM stg.ads
UNION ALL SELECT 7, 'clean.ad', 'data-job ad without repeats', 'ad_id', count(*) FROM clean.ad
UNION ALL SELECT 8, 'clean.ad_skill', 'ad and skill named', 'ad_id, skill_id', count(*) FROM clean.ad_skill
UNION ALL SELECT 9, 'clean.demand_week', 'country, sector and full week', 'country_code, sector, week_start', count(*) FROM clean.demand_week
UNION ALL SELECT 10, 'clean.skill_selected', 'studied skill', 'skill_id', count(*) FROM clean.skill_selected;
