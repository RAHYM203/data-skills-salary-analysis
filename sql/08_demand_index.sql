-- Weekly averages of the Indeed index, full weeks only (Monday start).
-- "Data & Analytics" exists for US, GB, DE, CA and AU. France only has "Software Development".
CREATE OR REPLACE TABLE clean.demand_day AS
SELECT jobcountry AS country_code, date::DATE AS day, variable, display_name AS sector,
       indeed_job_postings_index::DOUBLE AS index_value
FROM raw.indeed WHERE display_name IN ('Data & Analytics', 'Software Development');

CREATE OR REPLACE TABLE clean.demand_week AS
SELECT country_code, sector, date_trunc('week', day)::DATE AS week_start,
       avg(index_value) AS index_value, count(*) AS days
FROM clean.demand_day WHERE variable = 'total postings'
GROUP BY ALL HAVING count(*) = 7;

ALTER TABLE clean.demand_week ADD PRIMARY KEY (country_code, sector, week_start);
