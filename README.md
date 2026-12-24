# Which data skill goes with higher pay?

**AWS, Apache Spark and Snowflake: data professionals who use one of them earn about 10% more than similar people who do not.**

US job ads show a smaller gap, 2% to 3%, and only Spark's survives a correction for testing many skills. So read 10% as the high end. For a typical US data employee the survey gap is worth $13,100 to $15,500 a year, the job-ad gap $3,100 to $5,100. Both describe groups of people. Neither proves that learning the tool changes your own pay.

This is for data professionals deciding what to learn next, and for managers who set their pay.

<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/pay_gap_phone_dark.png"><source media="(max-width: 600px)" srcset="docs/img/pay_gap_phone.png"><source media="(prefers-color-scheme: dark)" srcset="docs/img/pay_gap_dark.png"><img src="docs/img/pay_gap.png" width="760" alt="Pay gaps for nine skills. The Snowflake gap falls from +45% among all people to +10% among similar people, the AWS gap from +30% to +11%. SQL and Python show no clear gap, R a lower one."></picture>

*How to read this: the pale bar compares everybody who uses a tool with everybody who does not. The solid bar compares only similar people. The thin line is the likely range; where it touches "same pay", there may be no gap at all.*

| Term | In everyday words |
| --- | --- |
| Raw gap | Average pay of all users against all non-users. Snowflake is popular in the United States, where pay is high, so its raw gap is mostly geography. |
| Adjusted gap | The gap that is left after accounting for country, role, experience, education, company size and other skills. In short: similar people compared. This is the figure to use. |
| 95% interval | The likely range. A small group gives a wide range, and a range that includes zero means the gap is not clear. |

## What to do with it

The right choice depends on your role. A tool is listed here only if people in that role show a clear pay gap on their own answers and at least 5% of ads for the role name it.

| If you are a | Look at | Pay gap in the survey, your role only | Pay gap in US ads for your role | Named in ads for your role |
| --- | --- | ---: | ---: | ---: |
| Data engineer | AWS or Spark | AWS +12% (+7% to +18%)<br>Spark +13% (+7% to +20%) | AWS +1%, not clear<br>Spark +2%, not clear | 38%<br>38% |
| Data scientist or ML engineer | AWS | +11% (+6% to +16%) | +4% (+1% to +7%) | 20% |
| Data analyst | SQL and Python; no tool for pay alone | no clear gap | SQL +5% (+3% to +8%)<br>Python +6% (+4% to +9%) | 57%<br>34% |

For an analyst AWS is a weak choice: only 6% of analyst ads name it, and analysts alone show no clear gap for it (-4% to +17%). Snowflake goes with higher pay overall, but it is not a first pick in any role: few scientist or analyst ads name it, and among engineers alone its gap is not clear once you correct for testing many skills.

Python is the odd one out. In US ads it has the largest gap of all 25 skills, +6%. In the survey it has none, perhaps because 4,444 of 5,101 people there already use it.

Do not try to rank AWS against Spark. Their gaps cannot be told apart, so take the one that ads in your country ask for. The [decision guide](docs/decision_guide.md) has all 25 skills and three worked examples. If you set salaries, start with the [pay ranges](docs/pay_ranges.md).

**Try it for your own profile.** The dashboard asks for your country, role, experience and current skills, then suggests a next step. GitHub cannot run it, so download the repository and open `docs/index.html`.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/dashboard_dark.png"><img src="docs/img/dashboard.png" width="760" alt="The dashboard for a data engineer in Germany who knows Python and SQL. It suggests looking at AWS next."></picture>

## How far can you trust it?

I tried to break the main result in several ways. [Findings](docs/findings.md) has the details.

- **Without a model.** A plain SQL comparison inside groups with the same country, role, experience level and year gives +16% for AWS. That is higher than the regression, partly because it ignores the other skills people have.
- **With the median, and reweighted for people who leave out their pay.** AWS stays at +10% and +12%, Snowflake at +7% and +9%.
- **In a second source.** Five of 22 skills point clearly the same way in the survey and in 13,903 US job ads; luck alone would give about 2.5, and five or more about 5% of the time. That is weak support. AWS, Spark and Snowflake each fail at least one of four stricter checks in the ads.
- **In each country.** The AWS gap is above zero in all 12 countries with enough answers, but only after they borrow information from each other. Alone, only the United States shows it firmly.
- **Over time.** AWS is clear in each of the four survey years, Snowflake in only two. Spark was last asked about in 2024, so its gap today is unknown.

## Three traps in the data

1. **The job ads put 21,781 US jobs in Sudan.** The country column holds the search location, and not one of these ads names a place in Sudan. Left alone, Sudan would look like a leading data market.
2. **Most advertised pay outside the US is not an offer.** 86% of it comes from one website and repeats the same dollar amounts in many countries. I left it out.
3. **The forecast that won on past data lost later.** For job-ad demand, a trend model cut the error by 48% in the United States on forecasts before 2025. From 2025 on it was 19% worse than assuming no change, and it lost in the other four countries too. The published 12-week forecast is therefore "no change", with a range.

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
