# Which data skill goes with higher pay?

**Data professionals who use AWS, Apache Spark or Snowflake earn about 10% more than similar people who do not.** That is the result among 5,101 people who answered the Stack Overflow survey between 2023 and 2026.

US job ads that name these tools offer only 2% to 3% more. An ad shows an offer and the survey shows total earnings, so the two are not the same measure, and I cannot say which is closer to what the tool itself is worth. For a typical US data employee the survey gap comes to $13,100 to $15,500 a year and the ad gap to $3,100 to $5,100. Neither proves that learning the tool changes your own pay.

This is for data professionals deciding what to learn next, and for managers who set their pay.

<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/pay_gap_phone_dark.png"><source media="(max-width: 600px)" srcset="docs/img/pay_gap_phone.png"><source media="(prefers-color-scheme: dark)" srcset="docs/img/pay_gap_dark.png"><img src="docs/img/pay_gap.png" width="760" alt="Pay gaps for nine skills. The Snowflake gap falls from +45% among all people to +10% among similar people, the AWS gap from +30% to +11%. SQL and Python show no clear gap, R a lower one."></picture>

*How to read this: the pale bar compares everybody who uses a tool with everybody who does not. The solid bar compares only similar people. The thin line is the likely range; where it touches "same pay", there may be no gap at all.*

| Term | In everyday words |
| --- | --- |
| Raw gap | Pay of all users against all non-users, averaged so that a few huge salaries count less. Snowflake is popular in the United States, where pay is high, so its raw gap is mostly geography. |
| Adjusted gap | The gap that is left after accounting for country, role, experience, education, company size and other skills. In short: similar people compared. This is the figure to use. |
| 95% interval | The likely range. A small group gives a wide range, and a range that includes zero means the gap is not clear. |

## What to do with it

Pick a tool that goes with higher pay in both sources and that at least 15% of the job ads for your role name.

| If you are a | Look at | Named in ads for the role | Survey pay gap in the role | US ads pay gap in the role |
| --- | --- | ---: | ---: | ---: |
| Data engineer | AWS | 38% | +12% (+7% to +18%) | +1% (-1% to +4%) |
| | or Spark | 38% | +13% (+7% to +20%) | +2% (0% to +5%) |
| | then Snowflake | 17% | +6% (+1% to +11%) | +3% (+1% to +5%) |
| Data scientist or ML engineer | Spark | 21% | +6% (-1% to +14%) | +4% (+1% to +7%) |
| | or AWS | 20% | +11% (+6% to +16%) | +4% (+1% to +7%) |
| Data analyst | SQL and Python | 57%, 34% | not clear | SQL +5%, Python +6% |

The advice differs by role because demand does, not because the pay gap does. Only 6% of analyst ads name AWS. Between the roles the pay gaps of these tools do not differ clearly: for AWS, engineers against analysts is +6% (-5% to +18%). Within a single role the ranges are wide, and some include zero.

Python is the open question. US ads that name it offer +6%, the largest gap of all 25 skills, yet the survey shows -4% (-8% to +1%). The difference is too large to be chance. Part of it is about who is hiring: within the same company the ad gap falls to +3%.

If you set salaries, use the [pay ranges](docs/pay_ranges.md) by role, country and experience, and do not pay 45% extra for Snowflake because a salary table shows it. The [decision guide](docs/decision_guide.md) has all 25 skills and three worked examples.

**Try it for your own profile.** The dashboard asks for your country, role, experience and current skills, then suggests a next step. GitHub cannot run it, so download the repository and open `docs/index.html`.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/dashboard_dark.png"><img src="docs/img/dashboard.png" width="760" alt="The dashboard for a data engineer in Germany who knows Python and SQL. It suggests looking at AWS or Spark next."></picture>

## How far can you trust it?

I tried to break the main result. [Findings](docs/findings.md) has the details.

- **Other methods.** Depending on the tool and the method, the survey gap runs from 7% (Snowflake, median) to 16% (AWS, a plain SQL comparison of matched groups).
- **A second source.** Five of 22 skills are clear in the same direction in the survey and in 13,903 US job ads. Luck alone gives five or more about 5% of the time, so this is weak support. Of four stricter checks on the ads, AWS fails three, Snowflake two and Spark one.
- **Each country.** The AWS gap is above zero in all 12 countries with enough answers, but only after they borrow information from each other. Alone, only the United States shows it firmly.
- **Each year.** AWS is clear in all four survey years, Snowflake in two. Spark was last asked about in 2024 (3,412 people), so its gap today is unknown.

## Three traps in the data

1. **The job ads put 21,781 US jobs in Sudan.** The country column holds the search location, and not one of these ads names a place in Sudan. Left alone, Sudan would look like a leading data market.
2. **Most advertised pay outside the US is not an offer.** 86% of it comes from one website and repeats the same dollar amounts in many countries. I left it out.
3. **The best forecast on past data stopped working.** For job-ad demand, a trend model cut the error by 48% in the United States on forecasts before 2025. From 2025 on it did not beat "no change" in any of five countries, and was clearly worse in Canada and the United Kingdom. The published 12-week forecast is therefore "no change", with a range.

[Data quality](docs/data_quality.md) lists every problem, its size and what I did about it.

## How it was built

| Step | What it does | Where |
| --- | --- | --- |
| SQL | Twelve DuckDB files turn four survey years and 785,741 job ads into tested tables with one row per person, ad and skill | [sql/](sql), start with [04_survey_workers.sql](sql/04_survey_workers.sql) and [12_matched_groups.sql](sql/12_matched_groups.sql) |
| Skills | 25 skills chosen by how common they are, before pay was looked at | [sql/09_skill_selection.sql](sql/09_skill_selection.sql) |
| Models | Regression of log pay with robust errors, correction for testing many skills, partial pooling for small countries | [models.py](src/skillpay/models.py), [stats.py](src/skillpay/stats.py) |
| Demand | Four forecast models, chosen on one period and tested on a later one | [forecast.py](src/skillpay/forecast.py) |
| Tests | Unique keys, joins, a small sample with known answers, simulated data, and five headline numbers calculated a second time from the raw files, without the SQL or model code. Tests that need the raw files run in the rebuild, not in the GitHub check | [tests/](tests) |

[Method](docs/method.md) explains the data model, the statistics and every definition. [Decisions](docs/decisions.md) lists the choices that could have gone another way.

## Limits

- The survey answers come from Stack Overflow users who volunteered, not from a random sample. 2,259 of the 5,101 usable answers are from 2023.
- The survey records that someone uses a tool, not how well. Ability, employer quality and city are missing and could explain part of the gap.
- Usable pay in job ads exists only for the United States in 2023. The share of ads that name a skill is from 2023 as well.
- Excel, Power BI and Tableau are not in the survey, so for them there is only the US ads figure.

## Rebuild it

You need Python 3.12 or newer and about 2 GB of disk space. No account or key is required.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

This downloads the pinned files, checks their checksums, builds the database, runs the models and tests, and writes the charts, documents and dashboard. It takes about three minutes after the download. Every estimate in the text is filled in from [results/](results).

## Data and licences

Stack Overflow Developer Survey 2023-2026 (ODbL 1.0) · Data jobs dataset by Luke Barousse (Apache-2.0) · Indeed Hiring Lab Job Postings Index (CC BY 4.0) · Eurostat and World Bank (CC BY 4.0). Addresses, dates and checksums are in [data/manifest.csv](data/manifest.csv), the terms in [DATA_LICENCES.md](DATA_LICENCES.md). The code is under the [MIT licence](LICENSE).

Rahym, [github.com/RAHYM203](https://github.com/RAHYM203)
