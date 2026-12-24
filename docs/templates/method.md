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

{{block sources}}

The year in a survey file's name is the survey year. `indeed_vintage2025_*` is the same index as published in December 2025, used only to measure revisions.

## Main tables

The SQL files build these tables in DuckDB. "Key" is what identifies one row, and [tests/test_tables.py](../tests/test_tables.py) checks that it is unique.

{{block model_tables}}

## Adjusted gap

The adjusted gap comes from a linear regression of the logarithm of pay on all studied skills at once, with controls for country, year, experience (nine bands), role, education, company size, work setting, employment type and the number of other tools. Robust (HC3) standard errors allow pay to vary more in some groups than in others. Skills that were asked only in some years are estimated on those years.

This is how the gap changes as controls are added:

{{block ladder}}

The steps work differently by skill. Country explains most of Snowflake's raw gap. For AWS, experience, role and job details together are the largest single step. For Spark and BigQuery the raw gap is too small, because many users live in lower-paying countries. The size of each step depends on the order in which controls are added.

## Could an unmeasured factor explain the gap?

It could. The table shows how strong such a factor would have to be: the share of the remaining variation in both pay and skill use that it must explain (method: Cinelli and Hazlett, 2020). The last columns give the same shares for things the survey does measure.

{{block hidden}}

After the other controls, experience explains much of pay but hardly predicts who uses these tools. A hidden factor would need to be linked with both.

Industry and people management are two candidates. Among the {{robustness | variant=Same people, with industry and manager controls,skill_id=aws | n | int}} people who answered both questions, adding them moves the AWS gap from {{robustness | variant=Only people who stated industry and manager role,skill_id=aws | gap | pct1}} to {{robustness | variant=Same people, with industry and manager controls,skill_id=aws | gap | pct1}}, so they explain little. Ability, quality of the employer and city remain untested.

## Countries, roles and experience

The model lets each skill's gap differ by country, role and experience group. It assumes that these differences are spread around the overall gap, and estimates from the data how wide that spread is. Small groups are pulled towards the overall gap, while large groups keep their own result (partial pooling). The effects of country, role and experience are added; the model does not look for special combinations of the three. The estimated spread between countries is small, about {{between_group_spread | years=2023-2026 | between_countries | num2}} on the log scale, or 4 percentage points.

Four assumptions sit behind these estimates. Pay varies by the same amount around the model in every group, unlike in the main model, whose robust errors allow for differences. All skills share one spread per grouping. The spreads are tried on a grid from 0 to 0.14 on the log scale, and larger ones are made less likely in advance (a normal prior with scale 0.10). If pay in a country is noisier than average, its interval here is too narrow, so the country-only results are a useful second look.

The country-only results are also corrected for testing up to 12 countries (Holm).

The interval for "Poland, analyst, 0-4 years" is therefore an estimate for that group, built mostly from other groups. The dashboard says so.

## Job ads

US ads with an employer's yearly pay get the same type of regression, on all 25 skills, short title, seniority words, month, state, remote, full-time and number of other tools. Standard errors are clustered by company, because one company posts many similar ads. Two checks are in [ad_gap_variants.csv](../results/ad_gap_variants.csv): the same model comparing only ads of the same company, and each role modelled alone.

## Robustness checks

The survey model is repeated with other outlier rules, periods, groups of people and controls. The full table is in [findings.md](findings.md#robustness-checks).

In the ads, adding hourly jobs lowers the AWS gap to {{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=aws | gap | pct1}} ({{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=aws | ci}}), so it no longer clearly differs from zero. Spark stays clear.

## Forecast

Four models are compared: last value (the baseline), last value plus the trend of the past 13 weeks, damped exponential smoothing, and an autoregressive model on weekly changes. From January 2022 each makes a forecast every second week using only earlier values, which is then compared with what followed over 12 weeks. A model replaces the baseline only if it clearly beats it over all dates and is not worse over the last 52 weeks. Ranges come from the size of past 12-week changes in the two years before each forecast.

{{block backtest}}

Backtests use today's revised history, so real-time errors would have been somewhat larger. In Australia the 95% range held slightly less often than it should. None of these models can foresee a sudden break, such as a recession.

Pay and single skills are not forecast, because the data has no usable time series for them.
