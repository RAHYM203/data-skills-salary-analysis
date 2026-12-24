CREATE OR REPLACE TABLE stg.ads AS
WITH parsed AS (
    SELECT raw_row, job_title_short, job_title, job_location, job_via, job_schedule_type,
           job_work_from_home = 'True' AS remote, job_country AS country_raw,
           job_posted_date::TIMESTAMP AS posted_at, salary_rate,
           try_cast(salary_year_avg AS DOUBLE) AS pay_year, try_cast(salary_hour_avg AS DOUBLE) AS pay_hour,
           company_name, job_skills,
           trim(regexp_replace(regexp_extract(coalesce(job_location, ''), '([^,]*)$', 1), '\(.*\)', '')) AS place_tail
    FROM raw.ads
)
SELECT *,
       -- job_country copies the search location. None of the ads filed under "Sudan" names a place
       -- there: all that name a place name a US one. The rest say "Anywhere" or nothing and came
       -- through the same search, so they move too. See audit.ads_place_check.
       CASE WHEN country_raw = 'Sudan'
                 THEN CASE WHEN place_tail ILIKE '%sudan%' THEN 'Sudan' ELSE 'United States' END
            ELSE country_raw END AS country,
       CASE WHEN regexp_matches(place_tail, '^[A-Z]{2}$') AND place_tail <> 'UK' THEN place_tail END AS us_state,
       job_location = 'Anywhere' OR job_location IS NULL AS location_unclear,
       -- Pay on Ai-Jobs.net looks like the site's own estimate (see docs/data_quality.md).
       coalesce(job_via ILIKE '%ai-jobs.net%', false) AS estimated_pay_site
FROM parsed;

-- Keep one copy of repeated ads, preferably one that states pay, then the earliest.
CREATE OR REPLACE TABLE clean.ad AS
SELECT raw_row AS ad_id, a.* EXCLUDE (raw_row, job_skills, place_tail), r.role,
       date_trunc('month', posted_at)::DATE AS posted_month, job_skills IS NOT NULL AS has_skills,
       -- True if the first copy gave no pay and a later copy did.
       (pay_year IS NOT NULL OR pay_hour IS NOT NULL)
           AND NOT first_value(pay_year IS NOT NULL OR pay_hour IS NOT NULL) OVER (same_ad ORDER BY posted_at, raw_row) AS pay_from_repeat,
       regexp_matches(lower(job_title), '\b(senior|sr|snr)\b') AS title_senior,
       regexp_matches(lower(job_title), '\b(lead|principal|staff|head|director|manager|vp|chief)\b') AS title_lead,
       regexp_matches(lower(job_title), '\b(junior|jr|entry|intern|internship|trainee|graduate|associate)\b') AS title_junior
FROM stg.ads a JOIN map.ad_roles r USING (job_title_short)
WINDOW same_ad AS (PARTITION BY company_name, job_title, job_location, country, job_skills)
QUALIFY row_number() OVER (same_ad ORDER BY (pay_year IS NULL AND pay_hour IS NULL), posted_at, raw_row) = 1;

ALTER TABLE clean.ad ADD PRIMARY KEY (ad_id);
