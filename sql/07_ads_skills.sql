-- job_skills is a text list such as ['sql', 'python'].
CREATE OR REPLACE TABLE clean.ad_token AS
SELECT DISTINCT a.ad_id, trim(u.token, ' ''"[]') AS token
FROM clean.ad a JOIN raw.ads r ON r.raw_row = a.ad_id, unnest(string_split(r.job_skills, ',')) AS u(token)
WHERE r.job_skills IS NOT NULL;

CREATE OR REPLACE TABLE clean.ad_skill AS
SELECT DISTINCT t.ad_id, m.skill_id FROM clean.ad_token t JOIN map.ad_skill_tokens m USING (token);

ALTER TABLE clean.ad_skill ADD PRIMARY KEY (ad_id, skill_id);
