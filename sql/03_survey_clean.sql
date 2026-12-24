CREATE SCHEMA IF NOT EXISTS clean;

-- Survey exchange rate: Stack Overflow used one rate per currency and year, so the
-- median of (USD pay / local pay) recovers it.
CREATE OR REPLACE TABLE clean.survey_rate AS
SELECT survey_year, left(currency_raw, 3) AS currency,
       median(pay_usd::DOUBLE / pay_local::DOUBLE) AS usd_per_local, count(*) AS n
FROM stg.survey
WHERE try_cast(pay_usd AS DOUBLE) > 0 AND try_cast(pay_local AS DOUBLE) >= 100
GROUP BY ALL
HAVING count(*) >= 3;

-- US consumer prices in June of each survey year. All pay is shown in June 2026 dollars.
CREATE OR REPLACE TABLE clean.us_prices AS
SELECT left(period, 4)::INT AS survey_year, value::DOUBLE AS us_cpi,
       max(value::DOUBLE) FILTER (period = '2026M06') OVER () / value::DOUBLE AS to_2026
FROM raw.cpi
WHERE country_code = 'USA' AND period IN ('2023M06', '2024M06', '2025M06', '2026M06');

-- PPP factors: World Bank to 2025. For 2026 (not yet published) the 2025 factor is
-- moved forward by local inflation relative to US inflation. Where the World Bank has no
-- monthly price index for the country (Australia, New Zealand, Serbia, Ukraine) the 2025
-- factor is kept unchanged.
CREATE OR REPLACE TABLE clean.ppp AS
WITH published AS (
    SELECT c.iso2, iso3, p.period::INT AS survey_year, p.value::DOUBLE AS ppp
    FROM raw.ppp p JOIN map.countries c USING (iso3)
    WHERE p.period::INT BETWEEN 2023 AND 2025
), local_cpi AS (
    SELECT country_code AS iso3,
           max(value::DOUBLE) FILTER (period = '2026M06') / max(value::DOUBLE) FILTER (period = '2025M06') AS growth
    FROM raw.cpi GROUP BY 1
), us AS (SELECT growth AS us_growth FROM local_cpi WHERE iso3 = 'USA')
SELECT iso2, survey_year, ppp, false AS extrapolated FROM published
UNION ALL
SELECT p.iso2, 2026, p.ppp * coalesce(l.growth / us.us_growth, 1), true
FROM published p LEFT JOIN local_cpi l USING (iso3) CROSS JOIN us
WHERE p.survey_year = 2025;

-- Everyone who works for pay, in any role, before the pay-outlier rule.
CREATE OR REPLACE TABLE stg.worker AS
WITH typed AS (
    SELECT s.*, r.role AS data_role,
           coalesce(c.country, CASE WHEN country_raw IS NULL THEN NULL ELSE 'Other countries' END) AS country,
           c.iso2, c.currency AS country_currency,
           try_cast(pay_usd AS DOUBLE) AS pay_usd_nominal,
           try_cast(pay_local AS DOUBLE) AS pay_local_reported,
           CASE WHEN try_cast(experience_total AS DOUBLE) BETWEEN 0 AND 60
                     THEN try_cast(experience_total AS DOUBLE)
                WHEN experience_coding = 'Less than 1 year' THEN 0
                WHEN experience_coding = 'More than 50 years' THEN 51
                ELSE try_cast(experience_coding AS DOUBLE) END AS experience_years,
           (employment_raw LIKE '%Employed%') AS is_employee,
           (employment_raw LIKE '%self-employed%') AS is_self_employed
    FROM stg.survey s
    LEFT JOIN map.survey_roles r ON r.survey_year = s.survey_year AND r.option_text = s.role_raw
    LEFT JOIN map.countries c ON c.survey_name = s.country_raw
)
SELECT survey_year || '-' || response_id AS respondent_id, survey_year, data_role,
       data_role IS NOT NULL AS is_data_role, coalesce(role_raw, 'Not stated') AS role_raw,
       country, iso2, country_currency, left(currency_raw, 3) AS pay_currency,
       pay_local_reported, pay_usd_nominal, pay_usd_nominal * p.to_2026 AS pay_usd_2026,
       experience_years,
       CASE WHEN experience_years < 5 THEN '0-4' WHEN experience_years < 10 THEN '5-9'
            WHEN experience_years >= 10 THEN '10+' END AS experience_group,
       CASE WHEN experience_years < 1 THEN '00' WHEN experience_years < 3 THEN '01-02'
            WHEN experience_years < 5 THEN '03-04' WHEN experience_years < 7 THEN '05-06'
            WHEN experience_years < 10 THEN '07-09' WHEN experience_years < 15 THEN '10-14'
            WHEN experience_years < 20 THEN '15-19' WHEN experience_years < 30 THEN '20-29'
            WHEN experience_years >= 30 THEN '30+' END AS experience_band,
       CASE WHEN education_raw LIKE 'Bachelor%' THEN 'bachelor' WHEN education_raw LIKE 'Master%' THEN 'master'
            WHEN education_raw LIKE 'Professional%' THEN 'doctoral or professional'
            WHEN education_raw LIKE 'Some college%' OR education_raw LIKE 'Associate%'
              OR education_raw LIKE 'Secondary%' OR education_raw LIKE 'Primary%' THEN 'below bachelor'
            ELSE 'other or not stated' END AS education,
       CASE WHEN company_size_raw LIKE 'Just me%' OR company_size_raw IN
                 ('2 to 9 employees', '10 to 19 employees', 'Less than 20 employees') THEN 'under 20'
            WHEN company_size_raw = '20 to 99 employees' THEN '20-99'
            WHEN company_size_raw IN ('100 to 499 employees', '500 to 999 employees') THEN '100-999'
            WHEN company_size_raw IN ('1,000 to 4,999 employees', '5,000 to 9,999 employees') THEN '1000-9999'
            WHEN company_size_raw = '10,000 or more employees' THEN '10000+'
            ELSE 'not stated' END AS company_size,
       CASE WHEN work_setting_raw = 'Remote' THEN 'remote' WHEN work_setting_raw = 'In-person' THEN 'in person'
            WHEN work_setting_raw LIKE 'Hybrid%' OR work_setting_raw LIKE 'Your choice%' THEN 'hybrid or flexible'
            ELSE 'not stated' END AS work_setting,
       CASE WHEN is_employee AND is_self_employed THEN 'both' WHEN is_self_employed THEN 'self-employed'
            ELSE 'employee' END AS employment_type,
       -- 2023-2024 ask about full-time directly. From 2025 there is no such option, so
       -- "employee, not studying full-time, no paid work under 30 hours" is the closest match.
       CASE WHEN survey_year <= 2024
            THEN employment_raw LIKE '%Employed, full-time%' AND NOT is_self_employed
                 AND employment_raw NOT LIKE '%Student%' AND employment_raw NOT LIKE '%part-time%'
            ELSE employment_raw = 'Employed'
                 AND coalesce(employment_extra, '') NOT LIKE '%Attending school (full-time)%'
                 AND coalesce(employment_extra, '') NOT LIKE '%paid work%' END AS full_time_employee,
       answered_tools,
       coalesce(languages, '') || ';' || coalesce(databases, '') || ';' || coalesce(cloud, '') || ';'
         || coalesce(dev_tools, '') || ';' || coalesce(libraries, '') AS tools_text
FROM typed JOIN clean.us_prices p USING (survey_year)
WHERE is_employee OR is_self_employed;

-- Pay-outlier rule, fixed before any skill result was seen:
--   (a) 1,000 to 1,000,000 USD a year, and
--   (b) within a factor of 8 of the country median (2026 dollars).
-- Rule (b) removes most monthly figures entered as yearly (they are 12 times too low).
CREATE OR REPLACE TABLE clean.country_pay_centre AS
SELECT country, median(pay_usd_2026) AS median_pay, count(*) AS n
FROM stg.worker WHERE pay_usd_nominal BETWEEN 1000 AND 1000000 AND country IS NOT NULL
GROUP BY country;

-- respondent_wide applies only rule (a), to test how much rule (b) matters.
-- clean.respondent applies both and is used everywhere else.
CREATE OR REPLACE TABLE clean.respondent_wide AS
SELECT w.* EXCLUDE (tools_text),
       r.usd_per_local AS survey_rate, x.ppp,
       w.pay_usd_nominal / r.usd_per_local / x.ppp * p.to_2026 AS pay_ppp_2026,
       -- count of all listed tools; the number outside the studied skills is added in step 04
       (SELECT count(DISTINCT t) FROM unnest(string_split(w.tools_text, ';')) AS u(t) WHERE trim(t) <> '') AS tools_listed,
       w.pay_usd_2026 / m.median_pay AS pay_to_country_median
FROM stg.worker w
JOIN clean.country_pay_centre m USING (country)
JOIN clean.us_prices p USING (survey_year)
LEFT JOIN clean.survey_rate r ON r.survey_year = w.survey_year AND r.currency = w.country_currency
LEFT JOIN clean.ppp x ON x.iso2 = w.iso2 AND x.survey_year = w.survey_year
WHERE w.pay_usd_nominal BETWEEN 1000 AND 1000000
  AND w.experience_years IS NOT NULL
  AND w.answered_tools;

CREATE OR REPLACE TABLE clean.respondent AS
SELECT * FROM clean.respondent_wide WHERE pay_to_country_median BETWEEN 1 / 8.0 AND 8;

-- Many respondents skip industry and people management, so these are only used in a robustness check.
CREATE OR REPLACE TABLE clean.respondent_industry AS
WITH answers AS (
    SELECT 2023 AS survey_year, ResponseId AS id, Industry AS industry, ICorPM AS manager FROM raw.survey_2023
    UNION ALL SELECT 2024, ResponseId, Industry, ICorPM FROM raw.survey_2024
    UNION ALL SELECT 2025, ResponseId, Industry, ICorPM FROM raw.survey_2025
    UNION ALL SELECT 2026, ResponseId, Industry, ICorPM FROM raw.survey_2026
)
SELECT survey_year || '-' || id AS respondent_id,
       CASE WHEN regexp_matches(lower(industry), 'fintech|financial|insurance') THEN 'finance'
            WHEN regexp_matches(lower(industry), 'software|information services|it services|computer systems') THEN 'technology'
            WHEN regexp_matches(lower(industry), 'manufactur|supply chain|energy|oil|utilities|engineering') THEN 'industry, energy, transport'
            WHEN regexp_matches(lower(industry), 'retail|wholesale|media|advertising|hospitality') THEN 'retail and media'
            WHEN regexp_matches(lower(industry), 'health') THEN 'healthcare'
            WHEN regexp_matches(lower(industry), 'education|government|research|non-profit') THEN 'public, education, research'
            ELSE 'other' END AS industry_group,
       manager ILIKE '%manager%' AS people_manager
FROM answers WHERE industry IS NOT NULL AND manager IS NOT NULL;
