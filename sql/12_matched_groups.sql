-- A check of the main result without a regression.
-- Users and non-users of a skill are compared only inside the same country, role, experience group
-- and survey year. The group differences are then averaged. A group counts for more when it holds
-- many users and many non-users: weight = users * others / (users + others).
CREATE OR REPLACE TABLE out.matched_gap AS
WITH person AS (
    SELECT k.skill_id, r.country, r.data_role, r.experience_group, r.survey_year,
           s.respondent_id IS NOT NULL AS uses_it, ln(r.pay_usd_2026) AS log_pay
    FROM clean.respondent r
    JOIN clean.skill_years y ON y.survey_year = r.survey_year AND y.asked
    JOIN clean.skill_selected k ON k.skill_id = y.skill_id
    LEFT JOIN clean.worker_skill s ON s.respondent_id = r.respondent_id AND s.skill_id = k.skill_id
    WHERE r.is_data_role AND r.country <> 'Other countries'
), matched AS (
    SELECT skill_id, country, count(*) FILTER (uses_it) AS users, count(*) FILTER (NOT uses_it) AS others,
           avg(log_pay) FILTER (uses_it) - avg(log_pay) FILTER (NOT uses_it) AS log_gap,
           -- squared distance of each person from the average of their own side of the group
           coalesce(var_pop(log_pay) FILTER (uses_it), 0) * count(*) FILTER (uses_it)
             + coalesce(var_pop(log_pay) FILTER (NOT uses_it), 0) * count(*) FILTER (NOT uses_it) AS spread
    FROM person
    GROUP BY skill_id, country, data_role, experience_group, survey_year
    HAVING users > 0 AND others > 0
), weighted AS (
    SELECT skill_id, users, others, log_gap, users * others / (users + others) AS weight,
           -- pay is noisier in some countries than in others, so each country has its own variance;
           -- 30 spare observations are needed for that, otherwise the variance of all countries is used
           CASE WHEN sum(users + others - 2) OVER same_country >= 30
                THEN sum(spread) OVER same_country / sum(users + others - 2) OVER same_country
                ELSE sum(spread) OVER same_skill / greatest(sum(users + others - 2) OVER same_skill, 1) END AS variance
    FROM matched
    WINDOW same_country AS (PARTITION BY skill_id, country), same_skill AS (PARTITION BY skill_id)
), averaged AS (
    SELECT skill_id, count(*) AS groups, sum(users) AS users, sum(others) AS others,
           sum(log_gap * weight) / sum(weight) AS log_gap,
           sqrt(sum(weight * variance)) / sum(weight) AS se
    FROM weighted
    GROUP BY skill_id
)
SELECT skill_id, groups, users, others, exp(log_gap) - 1 AS gap,
       exp(log_gap - 1.96 * se) - 1 AS low, exp(log_gap + 1.96 * se) - 1 AS high
FROM averaged
ORDER BY gap DESC;
