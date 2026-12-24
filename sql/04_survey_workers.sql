-- From survey answers to people with usable pay.
--   stg.worker              everyone who works for pay, any role
--   clean.respondent_wide   pay between 1,000 and 1,000,000 USD; experience and tools known
--   clean.respondent        also within a factor of 8 of the country median (used everywhere)

CREATE OR REPLACE TABLE stg.worker AS
WITH typed AS (
    SELECT survey_year || '-' || response_id AS respondent_id, s.*,
           try_cast(pay_usd AS DOUBLE) AS pay_usd_nominal,
           try_cast(pay_local AS DOUBLE) AS pay_local_reported,
           -- Total work experience if stated, otherwise years of professional coding.
           CASE WHEN try_cast(experience_total AS DOUBLE) BETWEEN 0 AND 60 THEN try_cast(experience_total AS DOUBLE)
                WHEN experience_coding = 'Less than 1 year' THEN 0
                WHEN experience_coding = 'More than 50 years' THEN 51
                ELSE try_cast(experience_coding AS DOUBLE) END AS experience_years,
           employment_raw LIKE '%Employed%' AS is_employee,
           employment_raw LIKE '%self-employed%' AS is_self_employed
    FROM stg.survey s
)
SELECT t.respondent_id, t.survey_year, r.role AS data_role, r.role IS NOT NULL AS is_data_role,
       coalesce(t.role_raw, 'Not stated') AS role_raw,
       CASE WHEN t.country_raw IS NOT NULL THEN coalesce(c.country, 'Other countries') END AS country,
       c.iso2, c.currency AS country_currency, left(t.currency_raw, 3) AS pay_currency,
       t.pay_local_reported, t.pay_usd_nominal, t.pay_usd_nominal * p.to_2026 AS pay_usd_2026,
       t.experience_years,
       CASE WHEN experience_years < 5 THEN '0-4' WHEN experience_years < 10 THEN '5-9'
            WHEN experience_years >= 10 THEN '10+' END AS experience_group,
       CASE WHEN experience_years < 1 THEN '00' WHEN experience_years < 3 THEN '01-02'
            WHEN experience_years < 5 THEN '03-04' WHEN experience_years < 7 THEN '05-06'
            WHEN experience_years < 10 THEN '07-09' WHEN experience_years < 15 THEN '10-14'
            WHEN experience_years < 20 THEN '15-19' WHEN experience_years < 30 THEN '20-29'
            WHEN experience_years >= 30 THEN '30+' END AS experience_band,
       coalesce(education.answer_group, 'other or not stated') AS education,
       coalesce(company.answer_group, 'not stated') AS company_size,
       coalesce(setting.answer_group, 'not stated') AS work_setting,
       CASE WHEN is_employee AND is_self_employed THEN 'both' WHEN is_self_employed THEN 'self-employed'
            ELSE 'employee' END AS employment_type,
       -- 2023-2024 ask about full-time directly. From 2025 there is no such option, so
       -- "employee, not studying full-time, no paid work under 30 hours" is the closest match.
       CASE WHEN t.survey_year <= 2024
            THEN employment_raw LIKE '%Employed, full-time%' AND NOT is_self_employed
                 AND employment_raw NOT LIKE '%Student%' AND employment_raw NOT LIKE '%part-time%'
            ELSE employment_raw = 'Employed'
                 AND coalesce(employment_extra, '') NOT LIKE '%Attending school (full-time)%'
                 AND coalesce(employment_extra, '') NOT LIKE '%paid work%' END AS full_time_employee,
       t.answered_tools
FROM typed t
JOIN clean.us_prices p USING (survey_year)
LEFT JOIN map.survey_roles r ON r.survey_year = t.survey_year AND r.option_text = t.role_raw
LEFT JOIN map.countries c ON c.survey_name = t.country_raw
LEFT JOIN map.survey_answers education ON education.question = 'education' AND education.answer = t.education_raw
LEFT JOIN map.survey_answers company ON company.question = 'company_size' AND company.answer = t.company_size_raw
LEFT JOIN map.survey_answers setting ON setting.question = 'work_setting' AND setting.answer = t.work_setting_raw
WHERE is_employee OR is_self_employed;

-- One row per person and tool ticked. Every later step that needs tools starts here.
CREATE OR REPLACE TABLE stg.worker_tool AS
SELECT DISTINCT w.respondent_id, w.survey_year, trim(u.tool) AS tool
FROM stg.worker w
JOIN stg.survey s ON s.survey_year || '-' || s.response_id = w.respondent_id,
     unnest(string_split(s.tools, ';')) AS u(tool)
WHERE trim(u.tool) <> '';

-- Rule (b) below removes most monthly figures entered as yearly, which are 12 times too low.
-- The limits were set before the skill models were run.
CREATE OR REPLACE TABLE clean.country_pay_centre AS
SELECT country, median(pay_usd_2026) AS median_pay, count(*) AS n
FROM stg.worker
WHERE pay_usd_nominal BETWEEN 1000 AND 1000000 AND country IS NOT NULL
GROUP BY country;

CREATE OR REPLACE TABLE clean.respondent_wide AS
WITH listed AS (
    SELECT respondent_id, count(*) AS tools_listed FROM stg.worker_tool GROUP BY 1
)
SELECT w.*, l.tools_listed, r.usd_per_local AS survey_rate, x.ppp,
       w.pay_usd_nominal / r.usd_per_local / x.ppp * p.to_2026 AS pay_ppp_2026,
       w.pay_usd_2026 / m.median_pay AS pay_to_country_median
FROM stg.worker w
JOIN listed l USING (respondent_id)
JOIN clean.country_pay_centre m USING (country)
JOIN clean.us_prices p USING (survey_year)
LEFT JOIN clean.survey_rate r ON r.survey_year = w.survey_year AND r.currency = w.country_currency
LEFT JOIN clean.ppp x ON x.iso2 = w.iso2 AND x.survey_year = w.survey_year
WHERE w.pay_usd_nominal BETWEEN 1000 AND 1000000        -- rule (a)
  AND w.experience_years IS NOT NULL
  AND w.answered_tools;

CREATE OR REPLACE TABLE clean.respondent AS
SELECT * FROM clean.respondent_wide
WHERE pay_to_country_median BETWEEN 1 / 8.0 AND 8;      -- rule (b)

-- Many people skip industry and people management, so these are only used in a robustness check.
CREATE OR REPLACE TABLE clean.respondent_industry AS
WITH answers AS (
    SELECT 2023 AS survey_year, ResponseId AS id, lower(Industry) AS industry, ICorPM AS manager FROM raw.survey_2023
    UNION ALL SELECT 2024, ResponseId, lower(Industry), ICorPM FROM raw.survey_2024
    UNION ALL SELECT 2025, ResponseId, lower(Industry), ICorPM FROM raw.survey_2025
    UNION ALL SELECT 2026, ResponseId, lower(Industry), ICorPM FROM raw.survey_2026
)
SELECT survey_year || '-' || id AS respondent_id,
       CASE WHEN regexp_matches(industry, 'fintech|financial|insurance') THEN 'finance'
            WHEN regexp_matches(industry, 'software|information services|it services|computer systems') THEN 'technology'
            WHEN regexp_matches(industry, 'manufactur|supply chain|energy|oil|utilities|engineering') THEN 'industry, energy, transport'
            WHEN regexp_matches(industry, 'retail|wholesale|media|advertising|hospitality') THEN 'retail and media'
            WHEN regexp_matches(industry, 'health') THEN 'healthcare'
            WHEN regexp_matches(industry, 'education|government|research|non-profit') THEN 'public, education, research'
            ELSE 'other' END AS industry_group,
       manager ILIKE '%manager%' AS people_manager
FROM answers
WHERE industry IS NOT NULL AND manager IS NOT NULL;

ALTER TABLE clean.respondent ADD PRIMARY KEY (respondent_id);
