-- Result tables that need no model, exported to results/.
CREATE SCHEMA IF NOT EXISTS out;

-- Demand: share of ads that ask for each skill, by role and country (at least 300 ads
-- that list skills). Ads with an unclear location are left out of country rows.
CREATE OR REPLACE TABLE out.demand_by_skill AS
WITH base AS (
    SELECT ad_id, role, country, location_unclear FROM clean.ad WHERE has_skills
), scoped AS (
    SELECT ad_id, 'All countries' AS country, 'all' AS role FROM base
    UNION ALL SELECT ad_id, 'All countries', role FROM base
    UNION ALL SELECT ad_id, country, 'all' FROM base WHERE NOT location_unclear
    UNION ALL SELECT ad_id, country, role FROM base WHERE NOT location_unclear
), totals AS (SELECT country, role, count(*) AS ads FROM scoped GROUP BY ALL HAVING count(*) >= 300)
SELECT t.country, t.role, k.skill_id, t.ads, count(s.ad_id) AS ads_with_skill,
       round(count(s.ad_id) / t.ads::DOUBLE, 4) AS share
FROM totals t CROSS JOIN clean.skill_selected k
JOIN scoped b ON b.country = t.country AND b.role = t.role
LEFT JOIN clean.ad_skill s ON s.ad_id = b.ad_id AND s.skill_id = k.skill_id
GROUP BY t.country, t.role, k.skill_id, t.ads ORDER BY 1, 2, 6 DESC;

-- Raw pay gap per skill: median pay of users against non-users, data roles, no adjustment.
CREATE OR REPLACE TABLE out.raw_gap AS
SELECT k.skill_id, count(s.respondent_id) AS users, count(*) - count(s.respondent_id) AS non_users,
       round(median(r.pay_usd_2026) FILTER (s.respondent_id IS NOT NULL)) AS median_users,
       round(median(r.pay_usd_2026) FILTER (s.respondent_id IS NULL)) AS median_non_users
FROM clean.respondent r
JOIN clean.skill_years y ON y.survey_year = r.survey_year AND y.asked
JOIN clean.skill_selected k ON k.skill_id = y.skill_id
LEFT JOIN clean.respondent_skill s ON s.respondent_id = r.respondent_id AND s.skill_id = k.skill_id
WHERE r.is_data_role GROUP BY 1;

-- Official statistics for context: mean gross yearly earnings of "Professionals"
-- (ISCO-08 group 2) in 2022, enterprises with 10 or more employees.
CREATE OR REPLACE TABLE out.eurostat_professionals AS
SELECT c.country, e.OBS_VALUE::DOUBLE AS mean_annual_eur_2022
FROM raw.eurostat_ses e JOIN map.countries c ON c.eurostat_geo = e.geo
WHERE e.isco08 = 'OC2' AND e.unit = 'EUR' AND e.indic_se = 'ERN' AND e.sizeclas = 'GE10' AND e.OBS_VALUE IS NOT NULL;

CREATE OR REPLACE TABLE out.eurostat_ict_ads AS
SELECT c.country, o.TIME_PERIOD AS quarter, o.OBS_VALUE::DOUBLE AS ict_share_of_ads_pct
FROM raw.eurostat_oja1 o JOIN map.countries c ON c.eurostat_geo = o.geo
WHERE o.unit = 'PC' AND o.OBS_VALUE IS NOT NULL ORDER BY 1, 2;

-- Pay ranges in local currency: pay as reported (USD figure divided by that year's survey rate), moved
-- to June 2026 with the country's own consumer prices. Countries without a monthly price index use US prices.
CREATE OR REPLACE TABLE out.local_pay AS
WITH prices AS (
    SELECT c.country, left(p.period, 4)::INT AS survey_year,
           max(p.value::DOUBLE) FILTER (p.period = '2026M06') OVER (PARTITION BY c.country) / p.value::DOUBLE AS to_2026
    FROM raw.cpi p JOIN map.countries c ON c.iso3 = p.country_code
    WHERE p.period IN ('2023M06', '2024M06', '2025M06', '2026M06')
), pay AS (
    SELECT r.country, r.data_role AS role, r.country_currency AS currency, r.survey_year, l.to_2026 IS NOT NULL AS local_prices,
           r.pay_usd_nominal / r.survey_rate * coalesce(l.to_2026, u.to_2026) AS pay_local
    FROM clean.respondent r LEFT JOIN prices l USING (country, survey_year) JOIN clean.us_prices u USING (survey_year)
    WHERE r.is_data_role AND r.employment_type = 'employee' AND r.survey_rate IS NOT NULL
)
SELECT country, role, any_value(currency) AS currency, bool_and(local_prices) AS local_prices, count(*) AS n,
       quantile_cont(pay_local, 0.25) AS p25, median(pay_local) AS median, quantile_cont(pay_local, 0.75) AS p75,
       round(avg((survey_year >= 2025)::INT), 4) AS share_2025_2026
FROM pay GROUP BY 1, 2 HAVING count(*) >= 30;
