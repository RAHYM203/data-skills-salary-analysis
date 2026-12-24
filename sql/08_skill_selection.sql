-- Skills are chosen by how common they are. Pay is not used here.
-- Used by at least 10% of data-role respondents (in the years it was asked) or named in at
-- least 10% of data-job ads; named in at least 1% of ads, so that somebody is hiring for it;
-- then the 25 with the highest average of the two shares.
CREATE OR REPLACE TABLE clean.skill_share AS
WITH survey AS (
    SELECT y.skill_id, count(s.respondent_id) / count(*)::DOUBLE AS survey_share,
           count(s.respondent_id) AS survey_users, count(*) AS survey_asked
    FROM clean.respondent r
    JOIN clean.skill_years y ON y.survey_year = r.survey_year AND y.asked
    LEFT JOIN clean.respondent_skill s ON s.respondent_id = r.respondent_id AND s.skill_id = y.skill_id
    WHERE r.is_data_role GROUP BY 1
), ads AS (
    SELECT skill_id, count(*) / (SELECT count(*) FROM clean.ad WHERE has_skills)::DOUBLE AS ad_share
    FROM clean.ad_skill GROUP BY 1
)
SELECT m.skill_id, m.label, m.skill_group, survey_share, survey_users, survey_asked, coalesce(ad_share, 0) AS ad_share,
       -- average over the sources that cover the skill
       CASE WHEN survey_share IS NULL THEN ad_share ELSE (survey_share + coalesce(ad_share, 0)) / 2 END AS mean_share
FROM map.skills m LEFT JOIN survey USING (skill_id) LEFT JOIN ads USING (skill_id);

CREATE OR REPLACE TABLE clean.skill_selected AS
SELECT *, row_number() OVER (ORDER BY mean_share DESC) AS rank,
       survey_share IS NOT NULL AS in_survey
FROM clean.skill_share
WHERE (coalesce(survey_share, 0) >= 0.10 OR ad_share >= 0.10) AND ad_share >= 0.01
QUALIFY rank <= 25;

-- Tools listed besides the studied skills. In the models this separates "knows this skill"
-- from "ticks many boxes".
CREATE OR REPLACE TABLE clean.respondent_breadth AS
SELECT r.respondent_id,
       r.tools_listed - count(o.option_text) AS other_tools
FROM clean.respondent_wide r
LEFT JOIN (
    SELECT w.respondent_id, m.option_text
    FROM stg.worker w, unnest(string_split(w.tools_text, ';')) AS u(t)
    JOIN map.survey_skill_options m ON m.survey_year = w.survey_year AND m.option_text = trim(u.t)
    JOIN clean.skill_selected s ON s.skill_id = m.skill_id
    GROUP BY ALL
) o USING (respondent_id)
GROUP BY r.respondent_id, r.tools_listed;

CREATE OR REPLACE TABLE clean.ad_breadth AS
SELECT t.ad_id, count(*) - count(s.skill_id) AS other_tools
FROM clean.ad_token t LEFT JOIN map.ad_skill_tokens m USING (token)
LEFT JOIN clean.skill_selected s ON s.skill_id = m.skill_id
GROUP BY 1;
