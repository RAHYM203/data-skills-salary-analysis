# Method

## Pipeline

```
data/raw, data/snapshots   pinned downloads, never edited
        |  sql/01-02       load as text, give four survey years one set of columns
        |  sql/03-07       clean respondents, ads, skills and weekly demand
        |  sql/08          choose 25 skills from how common they are
        |  sql/09-10       audit counts and summary tables
        v
src/skillpay/models.py     adjusted gaps, countries, ads, robustness
src/skillpay/forecast.py   backtests and forecast
src/skillpay/decide.py     decision classes and examples
        v
results/*.csv              published numbers
        v
render.py, dashboard.py    fill the documents and the dashboard from results/
```

## Files used

| File | Rows | Columns | From | To | Licence |
| --- | ---: | ---: | ---: | ---: | ---: |
| `survey_2023.csv` | 89,184 | 84 | 2023 | 2023 | ODbL 1.0 |
| `survey_2024.csv` | 65,437 | 114 | 2024 | 2024 | ODbL 1.0 |
| `survey_2025.csv` | 49,191 | 172 | 2025 | 2025 | ODbL 1.0 |
| `survey_2026.csv` | 30,903 | 212 | 2026 | 2026 | ODbL 1.0 |
| `survey_schema_2023.csv` | 78 | 6 | 2023 | 2023 | ODbL 1.0 |
| `survey_schema_2024.csv` | 87 | 6 | 2024 | 2024 | ODbL 1.0 |
| `survey_schema_2025.csv` | 139 | 6 | 2025 | 2025 | ODbL 1.0 |
| `survey_schema_2026.csv` | 212 | 10 | 2026 | 2026 | ODbL 1.0 |
| `data_jobs.csv` | 785,741 | 17 | 2023-01-01 | 2023-12-31 | Apache-2.0 |
| `indeed_sector_US.csv` | 234,906 | 5 | 2020-02-01 | 2026-12-04 | CC BY 4.0 |
| `indeed_sector_GB.csv` | 244,902 | 5 | 2020-02-01 | 2026-12-04 | CC BY 4.0 |
| `indeed_sector_DE.csv` | 224,910 | 5 | 2020-02-01 | 2026-12-04 | CC BY 4.0 |
| `indeed_sector_CA.csv` | 234,906 | 5 | 2020-02-01 | 2026-12-04 | CC BY 4.0 |
| `indeed_sector_AU.csv` | 234,906 | 5 | 2020-02-01 | 2026-12-04 | CC BY 4.0 |
| `indeed_sector_FR.csv` | 169,932 | 5 | 2020-02-01 | 2026-12-04 | CC BY 4.0 |
| `indeed_vintage2025_US.csv` | 192,780 | 5 | 2020-02-01 | 2025-12-12 | CC BY 4.0 |
| `indeed_vintage2025_GB.csv` | 209,916 | 5 | 2020-02-01 | 2025-12-12 | CC BY 4.0 |
| `indeed_vintage2025_DE.csv` | 175,644 | 5 | 2020-02-01 | 2025-12-12 | CC BY 4.0 |
| `indeed_vintage2025_CA.csv` | 214,200 | 5 | 2020-02-01 | 2025-12-12 | CC BY 4.0 |
| `indeed_vintage2025_AU.csv` | 201,348 | 5 | 2020-02-01 | 2025-12-12 | CC BY 4.0 |
| `worldbank_ppp.csv` | 685 | 5 | 2022 | 2025 | CC BY 4.0 |
| `worldbank_cpi_monthly.csv` | 5,526 | 5 | 2023M01 | 2026M08 | CC BY 4.0 |
| `eurostat_oja1.csv` | 8,885 | 5 | 2019-Q4 | 2026-Q3 | CC BY 4.0 |
| `eurostat_oja2.csv` | 5,611 | 6 | 2019-Q4 | 2026-Q3 | CC BY 4.0 |
| `eurostat_ses22_annual.csv` | 648 | 10 | 2022 | 2022 | CC BY 4.0 |

The year in a survey file's name is the survey year. `indeed_vintage2025_*` is the same index as published in December 2025, used only to measure revisions.

## Main tables

The SQL files build these tables in DuckDB. "Key" is what identifies one row, and [tests/test_tables.py](../tests/test_tables.py) checks that it is unique.

| Table | One row per | Key | Rows |
| --- | --- | --- | ---: |
| `stg.survey` | survey answer, all roles and years | `survey_year, response_id` | 234,715 |
| `stg.worker` | person who works for pay, any role | `respondent_id` | 194,008 |
| `clean.respondent` | worker with usable pay, experience and tools | `respondent_id` | 96,561 |
| `clean.respondent_skill` | person and skill used | `respondent_id, skill_id` | 760,736 |
| `clean.skill_years` | skill and survey year, with a flag if it was asked | `skill_id, survey_year` | 224 |
| `stg.ads` | job ad as published, country repaired | `raw_row` | 785,741 |
| `clean.ad` | data-job ad without repeats | `ad_id` | 617,144 |
| `clean.ad_skill` | ad and skill named | `ad_id, skill_id` | 2,425,552 |
| `clean.demand_week` | country, sector and full week | `country_code, sector, week_start` | 3,916 |
| `clean.skill_selected` | studied skill | `skill_id` | 25 |

## Adjusted gap

The adjusted gap comes from a linear regression of the logarithm of pay on all studied skills at once, with controls for country, year, experience (nine bands), role, education, company size, work setting, employment type and the number of other tools. Robust (HC3) standard errors allow pay to vary more in some groups than in others. Skills that were asked only in some years are estimated on those years.

This is how the gap changes as controls are added:

| Skill | Raw | + country, year | + experience, role, job | + other studied skills | + number of other tools |
| --- | ---: | ---: | ---: | ---: | ---: |
| Snowflake | +45% | +20% | +13% | +10% | +10% |
| AWS | +30% | +24% | +15% | +11% | +11% |
| Kubernetes | +26% | +27% | +15% | +9% | +9% |
| Bash / shell | +20% | +10% | +5% | +2% | +1% |
| Apache Spark | +16% | +26% | +13% | +10% | +10% |
| Docker | +14% | +18% | +9% | +2% | +1% |
| BigQuery | +7% | +16% | +10% | +8% | +9% |
| R | +1% | -8% | -9% | -7% | -7% |
| MySQL / MariaDB | -22% | -8% | -5% | -7% | -8% |

The steps work differently by skill. Country explains most of Snowflake's raw gap. For AWS, experience, role and job details together are the largest single step. For Spark and BigQuery the raw gap is too small, because many users live in lower-paying countries. The size of each step depends on the order in which controls are added.

## Could an unmeasured factor explain the gap?

It could. The table shows how strong such a factor would have to be: the share of the remaining variation in both pay and skill use that it must explain (method: Cinelli and Hazlett, 2020). The last columns give the same shares for things the survey does measure.

| Skill | Needed to bring the gap to zero | Needed for the interval to touch zero | Experience (pay / skill) | Role (pay / skill) | Company size (pay / skill) |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS | 9.2% | 6.7% | 14.7% / 0.2% | 2.6% / 1.0% | 2.3% / 0.0% |
| Apache Spark | 7.7% | 4.5% | 15.3% / 0.4% | 2.6% / 2.1% | 1.7% / 0.9% |
| Snowflake | 6.5% | 3.8% | 14.7% / 0.3% | 2.6% / 0.6% | 2.3% / 0.5% |
| BigQuery | 5.1% | 2.5% | 14.7% / 0.3% | 2.6% / 0.7% | 2.3% / 0.4% |
| Kubernetes | 6.2% | 3.6% | 14.7% / 0.3% | 2.6% / 0.2% | 2.3% / 0.5% |

After the other controls, experience explains much of pay but hardly predicts who uses these tools. A hidden factor would need to be linked with both.

Industry and people management are two candidates. Among the 3,584 people who answered both questions, adding them moves the AWS gap from +9.4% to +8.9%, so they explain little. Ability, quality of the employer and city remain untested.

## Countries, roles and experience

The model lets each skill's gap differ by country, role and experience group. It assumes that these differences are spread around the overall gap, and estimates from the data how wide that spread is. Small groups are pulled towards the overall gap, while large groups keep their own result (partial pooling). The effects of country, role and experience are added; the model does not look for special combinations of the three. The estimated spread between countries is small, about 0.04 on the log scale, or 4 percentage points.

Four assumptions sit behind these estimates. Pay varies by the same amount around the model in every group, unlike in the main model, whose robust errors allow for differences. All skills share one spread per grouping. The spreads are tried on a grid from 0 to 0.14 on the log scale, and larger ones are made less likely in advance (a normal prior with scale 0.10). If pay in a country is noisier than average, its interval here is too narrow, so the country-only results are a useful second look.

The country-only results are also corrected for testing up to 12 countries (Holm).

The interval for "Poland, analyst, 0-4 years" is therefore an estimate for that group, built mostly from other groups. The dashboard says so.

## Job ads

US ads with an employer's yearly pay get the same type of regression, on all 25 skills, short title, seniority words, month, state, remote, full-time and number of other tools. Standard errors are clustered by company, because one company posts many similar ads. Two checks are in [ad_gap_variants.csv](../results/ad_gap_variants.csv): the same model comparing only ads of the same company, and each role modelled alone.

## Robustness checks

The survey model is repeated with other outlier rules, periods, groups of people and controls. The full table is in [findings.md](findings.md#robustness-checks).

In the ads, adding hourly jobs lowers the AWS gap to +1.8% (-0.2% to +3.8%), so it no longer clearly differs from zero. Spark stays clear.

## Forecast

Four models are compared: last value (the baseline), last value plus the trend of the past 13 weeks, damped exponential smoothing, and an autoregressive model on weekly changes. From January 2022 each makes a forecast every second week using only earlier values, which is then compared with what followed over 12 weeks. A model replaces the baseline only if it clearly beats it over all dates and is not worse over the last 52 weeks. Ranges come from the size of past 12-week changes in the two years before each forecast.

| Country | Baseline error (index points) | Lowest-error model | Published | Its error | 80% range held | 95% range held | Error against baseline, last 52 weeks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| United States | 4.4 | recent trend: 2.6 | last value | 4.4 | 90% | 97% | - |
| United Kingdom | 4.4 | recent trend: 3.0 | last value | 4.4 | 92% | 98% | - |
| Germany | 3.7 | recent trend: 2.8 | damped smoothing | 2.8 | 91% | 97% | -10% |
| Canada | 6.7 | damped smoothing: 5.8 | last value | 6.7 | 90% | 98% | - |
| Australia | 7.4 | damped smoothing: 7.7 | last value | 7.4 | 79% | 93% | - |

Backtests use today's revised history, so real-time errors would have been somewhat larger. In Australia the 95% range held slightly less often than it should. None of these models can foresee a sudden break, such as a recession.

Pay and single skills are not forecast, because the data has no usable time series for them.
