-- One set of column names for four survey years, documented in mapping/survey_columns.csv.
-- Nothing is filtered here.
CREATE SCHEMA IF NOT EXISTS stg;

CREATE OR REPLACE TABLE stg.survey AS
SELECT 2023 AS survey_year, ResponseId AS response_id, CompTotal AS pay_local, ConvertedCompYearly AS pay_usd,
       Country AS country_raw, Currency AS currency_raw, DevType AS role_raw,
       Employment AS employment_raw, NULL::VARCHAR AS employment_extra,
       WorkExp AS experience_total, YearsCodePro AS experience_coding,
       EdLevel AS education_raw, OrgSize AS company_size_raw, RemoteWork AS work_setting_raw,
       LanguageHaveWorkedWith AS languages, DatabaseHaveWorkedWith AS databases,
       PlatformHaveWorkedWith AS cloud, ToolsTechHaveWorkedWith AS dev_tools, MiscTechHaveWorkedWith AS libraries,
       (LanguageHaveWorkedWith IS NOT NULL OR DatabaseHaveWorkedWith IS NOT NULL
        OR PlatformHaveWorkedWith IS NOT NULL OR ToolsTechHaveWorkedWith IS NOT NULL) AS answered_tools
FROM raw.survey_2023
UNION ALL
SELECT 2024, ResponseId, CompTotal, ConvertedCompYearly, Country, Currency, DevType, Employment, NULL,
       WorkExp, YearsCodePro, EdLevel, OrgSize, RemoteWork,
       LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith, ToolsTechHaveWorkedWith,
       MiscTechHaveWorkedWith,
       (LanguageHaveWorkedWith IS NOT NULL OR DatabaseHaveWorkedWith IS NOT NULL
        OR PlatformHaveWorkedWith IS NOT NULL OR ToolsTechHaveWorkedWith IS NOT NULL)
FROM raw.survey_2024
UNION ALL
-- 2025: developer tools were merged into the platform question; the library
-- question (pandas, Spark, PyTorch and others) and YearsCodePro were removed.
SELECT 2025, ResponseId, CompTotal, ConvertedCompYearly, Country, Currency, DevType, Employment, EmploymentAddl,
       WorkExp, NULL, EdLevel, OrgSize, RemoteWork,
       LanguageHaveWorkedWith, DatabaseHaveWorkedWith, PlatformHaveWorkedWith, NULL, NULL,
       (LanguageHaveWorkedWith IS NOT NULL OR DatabaseHaveWorkedWith IS NOT NULL
        OR PlatformHaveWorkedWith IS NOT NULL)
FROM raw.survey_2025
UNION ALL
-- 2026: most columns were renamed.
SELECT 2026, ResponseId, Compensation, ConvertedCompYearly, Country, Currency, Role, Employment, EmploymentAddl,
       WorkExp, NULL, Education, OrgSize, WorkSetting,
       LanguagesHaveWorkedWith, DatabasesHaveWorkedWith, CloudPlatHaveWorkedWith, NULL, NULL,
       (LanguagesHaveWorkedWith IS NOT NULL OR DatabasesHaveWorkedWith IS NOT NULL
        OR CloudPlatHaveWorkedWith IS NOT NULL)
FROM raw.survey_2026;
