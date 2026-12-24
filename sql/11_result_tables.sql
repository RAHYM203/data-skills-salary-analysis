-- Result tables that need no model. src/skillpay/decide.py exports them to results/.
CREATE SCHEMA IF NOT EXISTS out;

-- Share of ads that ask for each skill, by country and role, for groups of at least 300 ads that
-- list skills. Ads without a clear place count worldwide but not in any country.
CREATE OR REPLACE TABLE out.demand_by_skill AS
WITH ads AS (
    SELECT ad_id, role, CASE WHEN NOT location_unclear THEN country END AS country
    FROM clean.ad WHERE has_skills
), totals AS (
    SELECT country, role, grouping(country) AS all_countries, grouping(role) AS all_roles, count(*) AS ads
    FROM ads
    GROUP BY GROUPING SETS ((), (role), (country), (country, role))
    HAVING count(*) >= 300
), named AS (
    SELECT a.country, a.role, s.skill_id, grouping(a.country) AS all_countries, grouping(a.role) AS all_roles,
           count(*) AS ads_with_skill
    FROM ads a JOIN clean.ad_skill s USING (ad_id)
    GROUP BY GROUPING SETS ((s.skill_id), (s.skill_id, a.role), (s.skill_id, a.country), (s.skill_id, a.country, a.role))
)
SELECT CASE WHEN t.all_countries = 1 THEN 'All countries' ELSE t.country END AS country,
       CASE WHEN t.all_roles = 1 THEN 'all' ELSE t.role END AS role,
       k.skill_id, t.ads, coalesce(n.ads_with_skill, 0) AS ads_with_skill,
       round(coalesce(n.ads_with_skill, 0) / t.ads::DOUBLE, 4) AS share
FROM totals t
CROSS JOIN clean.skill_selected k
LEFT JOIN named n ON n.skill_id = k.skill_id
                 AND n.all_countries = t.all_countries AND n.country IS NOT DISTINCT FROM t.country
                 AND n.all_roles = t.all_roles AND n.role IS NOT DISTINCT FROM t.role
WHERE t.all_countries = 1 OR t.country IS NOT NULL
ORDER BY 1, 2, 6 DESC;

-- Raw pay gap per skill: median pay of users against non-users, data roles, no adjustment.
CREATE OR REPLACE TABLE out.raw_gap AS
SELECT k.skill_id, count(s.respondent_id) AS users, count(*) - count(s.respondent_id) AS non_users,
       round(median(r.pay_usd_2026) FILTER (s.respondent_id IS NOT NULL)) AS median_users,
       round(median(r.pay_usd_2026) FILTER (s.respondent_id IS NULL)) AS median_non_users
FROM clean.respondent r
JOIN clean.skill_years y ON y.survey_year = r.survey_year AND y.asked
JOIN clean.skill_selected k ON k.skill_id = y.skill_id
LEFT JOIN clean.worker_skill s ON s.respondent_id = r.respondent_id AND s.skill_id = k.skill_id
WHERE r.is_data_role
GROUP BY 1;

-- Official statistics for context: mean gross yearly earnings of "Professionals"
-- (ISCO-08 group 2) in 2022, enterprises with 10 or more employees.
CREATE OR REPLACE TABLE out.eurostat_professionals AS
SELECT c.country, e.OBS_VALUE::DOUBLE AS mean_annual_eur_2022
FROM raw.eurostat_ses e JOIN map.countries c ON c.eurostat_geo = e.geo
WHERE e.isco08 = 'OC2' AND e.unit = 'EUR' AND e.indic_se = 'ERN' AND e.sizeclas = 'GE10' AND e.OBS_VALUE IS NOT NULL;

CREATE OR REPLACE TABLE out.eurostat_ict_ads AS
SELECT c.country, o.TIME_PERIOD AS quarter, o.OBS_VALUE::DOUBLE AS ict_share_of_ads_pct
FROM raw.eurostat_oja1 o JOIN map.countries c ON c.eurostat_geo = o.geo
WHERE o.unit = 'PC' AND o.OBS_VALUE IS NOT NULL
ORDER BY 1, 2;

-- Pay in local currency: pay as reported (USD figure divided by that year's survey rate), moved to
-- June 2026 with the country's own consumer prices, or with US prices where there is no monthly index.
CREATE OR REPLACE TABLE out.local_pay AS
WITH prices AS (
    SELECT c.country, left(p.period, 4)::INT AS survey_year,
           max(p.value::DOUBLE) FILTER (p.period = '2026M06') OVER (PARTITION BY c.country) / p.value::DOUBLE AS to_2026
    FROM raw.cpi p JOIN map.countries c ON c.iso3 = p.country_code
    WHERE p.period IN ('2023M06', '2024M06', '2025M06', '2026M06')
), pay AS (
    SELECT r.country, r.data_role AS role, r.country_currency AS currency, r.survey_year, l.to_2026 IS NOT NULL AS local_prices,
           r.pay_usd_nominal / r.survey_rate * coalesce(l.to_2026, u.to_2026) AS pay_local
    FROM clean.respondent r
    LEFT JOIN prices l USING (country, survey_year)
    JOIN clean.us_prices u USING (survey_year)
    WHERE r.is_data_role AND r.employment_type = 'employee' AND r.survey_rate IS NOT NULL
)
SELECT country, role, any_value(currency) AS currency, bool_and(local_prices) AS local_prices, count(*) AS n,
       quantile_cont(pay_local, 0.25) AS p25, median(pay_local) AS median, quantile_cont(pay_local, 0.75) AS p75,
       round(avg((survey_year >= 2025)::INT), 4) AS share_2025_2026
FROM pay
GROUP BY 1, 2
HAVING count(*) >= 30;
