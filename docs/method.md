# Method

How the raw files become the figures in the README, from data model to forecast. The last section defines every metric.

- [Data model](#data-model)
- [From raw to adjusted](#from-raw-to-adjusted)
- [The same answer without a model](#the-same-answer-without-a-model)
- [Could something unmeasured explain it?](#could-something-unmeasured-explain-it)
- [Countries, roles and experience](#countries-roles-and-experience)
- [Job ads](#job-ads)
- [Who does not state pay](#who-does-not-state-pay)
- [Forecast](#forecast)
- [Tests](#tests)
- [Definitions](#definitions)

## Data model

```mermaid
flowchart LR
  A[4 survey files] --> B[stg.survey<br>one answer]
  M[(mapping/<br>names per year)] --> B
  B --> C[stg.worker<br>one person who works]
  B --> T[stg.worker_tool<br>person and tool]
  P[prices, exchange rates,<br>purchasing power] --> D
  C --> D[clean.respondent<br>one person with usable pay]
  T --> S[clean.worker_skill<br>person and skill]
  J[785,741 job ads] --> K[clean.ad<br>one ad, no repeats]
  K --> L[clean.ad_skill<br>ad and skill]
  D --> X([skill models])
  S --> X
  K --> X
  L --> X
  I[Indeed index] --> W[clean.demand_week<br>country and week] --> F([forecast])
  X --> R[results/*.csv]
  F --> R
  R --> O[README, docs, dashboard, memo]
```

People and skills are kept in separate tables, because one person has many skills and the survey asked different questions each year. `clean.skill_years` records what was asked, so that "does not use Spark" is never confused with "was not asked about Spark".

The SQL runs in file order, in three layers: `stg` gives the sources common names and types, `clean` applies the rules, and `out` holds summary tables. Hand-written lists in [mapping/](../mapping) translate answers, countries, roles and skills. [tests/test_tables.py](../tests/test_tables.py) checks that every key is unique and that no join adds or loses rows.

| Table | One row per | Key | Rows |
| --- | --- | --- | ---: |
| `stg.survey` | survey answer, all roles and years | `survey_year, response_id` | 234,715 |
| `stg.worker` | person who works for pay, any role | `respondent_id` | 194,008 |
| `clean.respondent` | worker with usable pay, experience and tools | `respondent_id` | 96,561 |
| `clean.worker_skill` | worker and skill used | `respondent_id, skill_id` | 1,230,046 |
| `clean.skill_years` | skill and survey year, with a flag if it was asked | `skill_id, survey_year` | 224 |
| `stg.ads` | job ad as published, country repaired | `raw_row` | 785,741 |
| `clean.ad` | data-job ad without repeats | `ad_id` | 617,144 |
| `clean.ad_skill` | ad and skill named | `ad_id, skill_id` | 2,425,552 |
| `clean.demand_week` | country, sector and full week | `country_code, sector, week_start` | 3,916 |
| `clean.skill_selected` | studied skill | `skill_id` | 25 |

## From raw to adjusted

The adjusted gap comes from a linear regression of the logarithm of pay. All studied skills enter together, so that a gap is not counted once for AWS and again for Snowflake when the same person uses both. The controls are country, survey year, experience in nine bands, role, education, company size, work setting, employment type, and the number of other tools a person ticked. Standard errors are robust (HC3), which allows pay to vary more in some groups than in others. Skills that were asked only in some years are estimated on those years.

Adding the controls one group at a time shows what the raw gap consists of:

| Skill | Raw | + country, year | + experience | + role, education, company | + other studied skills | + number of other tools |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Snowflake | +45% | +20% | +17% | +13% | +10% | +10% |
| AWS | +30% | +24% | +21% | +15% | +11% | +11% |
| Kubernetes | +26% | +27% | +22% | +15% | +9% | +9% |
| Bash / shell | +20% | +10% | +9% | +5% | +2% | +1% |
| Apache Spark | +16% | +26% | +22% | +13% | +10% | +10% |
| Docker | +14% | +18% | +17% | +9% | +2% | +1% |
| BigQuery | +7% | +16% | +14% | +10% | +8% | +9% |
| R | +1% | -8% | -8% | -9% | -7% | -7% |
| MySQL / MariaDB | -22% | -8% | -8% | -5% | -7% | -8% |

Country explains most of Snowflake's raw gap. For AWS country, role and employer, and the other skills each take off a similar part, experience a little less. Spark and BigQuery move the other way, because many of their users live in lower-paid countries. The size of a step depends on the order of the steps.

## The same answer without a model

A regression is easy to get wrong and hard to check by eye. So [sql/12_matched_groups.sql](../sql/12_matched_groups.sql) answers the question a second way. It compares users and non-users only inside the same country, role, experience group and survey year, then averages the differences. A group with many people on both sides counts for more:

```sql
averaged AS (
    SELECT skill_id, count(*) AS groups, sum(users) AS users, sum(others) AS others,
           sum(log_gap * weight) / sum(weight) AS log_gap,
           sqrt(sum(weight * variance)) / sum(weight) AS se
    FROM weighted
    GROUP BY skill_id
)
```

| Skill | Matched groups, SQL only | Groups | Users and others | Regression |
| --- | ---: | ---: | ---: | ---: |
| AWS | +16% (+13% to +20%) | 459 | 1,999 and 2,026 | +11% (+7% to +14%) |
| Apache Spark | +16% (+11% to +20%) | 229 | 748 and 1,747 | +10% (+6% to +15%) |
| Snowflake | +15% (+11% to +20%) | 256 | 635 and 2,350 | +10% (+6% to +14%) |
| BigQuery | +10% (+6% to +14%) | 329 | 756 and 2,728 | +9% (+4% to +14%) |
| SQL | -2% (-5% to +2%) | 406 | 2,552 and 1,222 | -2% (-5% to +2%) |
| Python | +4% (-1% to +9%) | 269 | 2,454 and 547 | -4% (-8% to +1%) |
| R | -9% (-12% to -5%) | 324 | 880 and 2,517 | -7% (-10% to -4%) |

The leading tools and R keep their direction. Python changes sign, but is unclear in both. Matched groups give larger gaps because they leave out the other skills, education and company. For the main result I use the regression, the more cautious of the two.

## Could something unmeasured explain it?

Yes. The table shows how strong such a factor would have to be: the share of the remaining variation that it must explain in both pay and skill use (the method of Cinelli and Hazlett, 2020). The last columns give the same shares for things the survey does measure.

| Skill | Needed to bring the gap to zero | Needed for the interval to touch zero | Experience (pay / skill) | Role (pay / skill) | Company size (pay / skill) |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS | 9.2% | 6.7% | 14.7% / 0.2% | 2.6% / 1.0% | 2.3% / 0.0% |
| Apache Spark | 7.7% | 4.5% | 15.3% / 0.4% | 2.6% / 2.1% | 1.7% / 0.9% |
| Snowflake | 6.5% | 3.8% | 14.7% / 0.3% | 2.6% / 0.6% | 2.3% / 0.5% |
| BigQuery | 5.1% | 2.5% | 14.7% / 0.3% | 2.6% / 0.7% | 2.3% / 0.4% |
| Kubernetes | 6.2% | 3.6% | 14.7% / 0.3% | 2.6% / 0.2% | 2.3% / 0.5% |

Once the other controls are in, experience still explains much of pay but hardly predicts who uses these tools. A factor like that could not produce the gap. A hidden factor would need to be linked with both. Ability is the obvious candidate, and it cannot be tested here.

Industry and people management can be tested. Among the 3,584 people who answered both questions, adding them moves the AWS gap from +9.4% to +8.9%.

Spark and the Python libraries were only asked about in 2023 and 2024, so the main AWS figure cannot adjust for them. In those two years it can: the AWS gap goes from +10.2% to +9.0%.

## Countries, roles and experience

Splitting the data by country, role and experience leaves a handful of people per cell and gaps that are mostly noise. The model therefore lets each skill's gap differ by country, role and experience group, and pulls small groups towards the overall gap. This is called partial pooling. Large groups keep most of their own result. How strongly small groups are pulled depends on how much the groups really differ, which is estimated from the data. The typical difference between countries is about 0.03 on the log scale, or 3 percentage points.

Unexplained pay differences are almost twice as large in India as in the Netherlands, so each country's answers are weighted by how noisy pay is there.

Assumptions worth knowing:

- Country, role and experience effects add up. Special combinations of the three are not modelled.
- All skills share one spread per grouping.
- Spreads are tried on a grid from 0 to 0.14 on the log scale, with larger ones made less likely in advance (a normal prior with scale 0.10). A finer grid gave the same results.

The interval for "Poland, analyst, 0 to 4 years" is thus an estimate for that group built mostly from other groups, and the dashboard says so. Country-only results are published next to it and corrected for testing up to 12 countries (Holm).

## Job ads

US ads with an employer's yearly pay get the same kind of regression, with all 25 skills and controls for short title, seniority words, month, state, remote work, full-time and number of other tools. Standard errors are grouped by company, because one company posts many similar ads. Results for hourly jobs, single roles, repeated ads and ads within one company are in [ad_gap_variants.csv](../results/ad_gap_variants.csv).

Survey pay and advertised pay are never averaged. One is what people earn in total, the other is an offer.

## Who does not state pay

Many respondents skip the pay question, and AWS users skip it a little less often than others. To see whether that matters, a logistic regression estimates each data worker's chance of giving usable pay from country, role, experience, education, company, year and skills. People who resemble those who stay silent then count for more. The AWS gap moves from +10.8% to +11.6% and Snowflake from +10.0% to +9.2%. This corrects for what is known about people. It cannot correct for hiding pay because the pay itself is low or high.

## Forecast

Four models forecast the Indeed index 12 weeks ahead: no change, the trend of the past 13 weeks, damped exponential smoothing, and an autoregressive model on weekly changes. From January 2022 each makes a forecast every second week, using only earlier values.

Choosing the best of several models on the same dates that measure it makes the winner look better than it is. So the models are chosen on forecasts that end before 2025 and judged on forecasts made from 2025 on. The winner is published only if its error is at least 5% lower there and a bootstrap interval for the difference excludes zero. None passed, so the forecast is "no change" everywhere. The numbers are in [findings](findings.md#5-demand-is-lower-than-a-year-ago-outside-the-us).

The ranges come from the size of past changes in the two years before each forecast. In Australia the 95% range held slightly less often than it should. Backtests use today's revised history, so real errors would have been somewhat larger, and no model here can foresee a sudden break such as a recession.

## Tests

Keys, joins, simulated data with known answers, and five headline numbers calculated again from the raw files without the SQL or model code. Tests that need the raw files run in the rebuild, not in the GitHub check. Estimates in the documents are filled in from [results/](../results), and the tests check that conclusions written in words still hold.

## Definitions

| Metric | Definition | Main caveat |
| --- | --- | --- |
| Data professional, survey | Works for pay; main role is data or business analyst, data scientist, machine learning specialist, AI/ML engineer or data engineer ([wording per year](../mapping/survey_roles.csv)) | People choose their own role |
| Data professional, ads | One of eight data titles assigned by the dataset's author ([list](../mapping/ad_roles.csv)) | Titles were assigned automatically |
| Skill, survey | Worked with the tool in the past year | Use, not level |
| Skill, ads | The tool's name was found in the ad | May be optional, or a list for the whole company |
| Annual pay | Total yearly pay before tax in US dollars at Stack Overflow's rate, moved to June 2026 with US consumer prices. Kept if between 1,000 and 1,000,000 USD and within a factor of 8 of the country median | Self-reported, includes bonuses |
| Advertised pay | Yearly pay in the ad, middle of a range, US employers only, 2023 dollars | About one US ad in eight shows any pay |
| Typical pay | Median and middle half of employees' pay. Self-employed people are in the skill models but not here | Volunteers, small groups |
| Purchasing-power pay | Pay in local currency ÷ World Bank factor for household consumption × US price change to June 2026 | The 2026 factor extends the 2025 one with local inflation |
| Experience | Years of work; where missing, years of professional coding | Two slightly different questions |
| Raw gap | exp(difference in mean log pay between users and non-users) − 1, a ratio of geometric means | Mixes the skill with country and seniority |
| Adjusted gap | exp(b) − 1, where b is the skill's coefficient in the regression above | Adjusts only for what the survey records |
| 95% interval | exp(b ± 1.96 × robust standard error) − 1 | Covers sampling error, not bias in who answers |
| Skill demand | Ads naming the skill ÷ ads that list at least one skill, 2023 | One year only |
| Demand index | Indeed job ads, seasonally adjusted, 1 February 2020 = 100, weekly average | Change over time, not number of jobs |
| Change in demand | Last four weeks ÷ the same four weeks a year earlier − 1. Under 5% is "about the same", 5% to 10% "slightly" | Covers the occupation, not a skill |
| Not enough data | Fewer than 30 people for a pay median; fewer than 100 data professionals in a country; fewer than 30 users or non-users of a skill in the country, role or experience group | A missing value is not evidence of no gap |

A skill is studied if at least 10% of data professionals use it or 10% of data-job ads name it, and at least 1% of ads name it. The 25 most common are kept. Pay plays no part in this. The full ranking is in [skill_selection.csv](../results/skill_selection.csv).
