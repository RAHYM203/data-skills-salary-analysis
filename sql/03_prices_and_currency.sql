-- Exchange rates, US prices and purchasing power, one row per currency or country and survey year.
CREATE SCHEMA IF NOT EXISTS clean;

-- Stack Overflow converted pay at one rate per currency and year, so the median of
-- (USD pay / local pay) recovers that rate.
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

-- Purchasing-power factors from the World Bank end in 2025. For 2026 the 2025 factor is moved
-- forward by local inflation relative to US inflation. Australia, New Zealand, Serbia and Ukraine
-- have no monthly price index there, so they keep the 2025 factor.
CREATE OR REPLACE TABLE clean.ppp AS
WITH published AS (
    SELECT c.iso2, iso3, p.period::INT AS survey_year, p.value::DOUBLE AS ppp
    FROM raw.ppp p JOIN map.countries c USING (iso3)
    WHERE p.period::INT BETWEEN 2023 AND 2025
), inflation AS (
    SELECT country_code AS iso3,
           max(value::DOUBLE) FILTER (period = '2026M06') / max(value::DOUBLE) FILTER (period = '2025M06') AS growth
    FROM raw.cpi GROUP BY 1
), us AS (
    SELECT growth AS us_growth FROM inflation WHERE iso3 = 'USA'
)
SELECT iso2, survey_year, ppp, false AS extrapolated FROM published
UNION ALL
SELECT p.iso2, 2026, p.ppp * coalesce(i.growth / us.us_growth, 1), true
FROM published p LEFT JOIN inflation i USING (iso3) CROSS JOIN us
WHERE p.survey_year = 2025;
