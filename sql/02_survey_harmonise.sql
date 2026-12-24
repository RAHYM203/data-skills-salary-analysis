-- One set of column names for four survey years. Nothing is filtered here.
-- mapping/survey_columns.csv lists the original column for every name and year.
CREATE SCHEMA IF NOT EXISTS stg;

CREATE OR REPLACE TABLE stg.survey AS
WITH every_year AS (
SELECT 2023 AS survey_year, ResponseId AS response_id, CompTotal AS pay_local, ConvertedCompYearly AS pay_usd,
       Country AS country_raw, Currency AS currency_raw, DevType AS role_raw,
       Employment AS employment_raw, NULL::VARCHAR AS employment_extra,
       WorkExp AS experience_total, YearsCodePro AS experience_coding,
       EdLevel AS education_raw, OrgSize AS company_size_raw, RemoteWork AS work_setting_raw,
       concat_ws(';', LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith,
                 ToolsTechHaveWorkedWith, MiscTechHaveWorkedWith) AS tools,
       coalesce(LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith,
                ToolsTechHaveWorkedWith) IS NOT NULL AS answered_tools
FROM raw.survey_2023
UNION ALL
SELECT 2024, ResponseId, CompTotal, ConvertedCompYearly, Country, Currency, DevType, Employment, NULL,
       WorkExp, YearsCodePro, EdLevel, OrgSize, RemoteWork,
       concat_ws(';', LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith,
                 ToolsTechHaveWorkedWith, MiscTechHaveWorkedWith),
       coalesce(LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith,
                ToolsTechHaveWorkedWith) IS NOT NULL
FROM raw.survey_2024
UNION ALL
-- 2025: developer tools were merged into the platform question. The library question (pandas,
-- Spark, PyTorch and others) and YearsCodePro were removed.
SELECT 2025, ResponseId, CompTotal, ConvertedCompYearly, Country, Currency, DevType, Employment, EmploymentAddl,
       WorkExp, NULL, EdLevel, OrgSize, RemoteWork,
       concat_ws(';', LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith),
       coalesce(LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith) IS NOT NULL
FROM raw.survey_2025
UNION ALL
-- 2026: most columns were renamed.
SELECT 2026, ResponseId, Compensation, ConvertedCompYearly, Country, Currency, Role, Employment, EmploymentAddl,
       WorkExp, NULL, Education, OrgSize, WorkSetting,
       concat_ws(';', LanguagesHaveWorkedWith, DatabasesHaveWorkedWith, CloudPlatHaveWorkedWith),
       coalesce(LanguagesHaveWorkedWith, DatabasesHaveWorkedWith, CloudPlatHaveWorkedWith) IS NOT NULL
FROM raw.survey_2026
)
SELECT survey_year || '-' || response_id AS respondent_id, * FROM every_year;
