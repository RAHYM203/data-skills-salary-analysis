# Which data skill goes with higher pay?

In four years of survey data, Snowflake users earn 45% more than everyone else in data. Most of that is not about Snowflake: many of its users live in the United States, where pay is high. I wanted to know what is left when you compare similar people.

**The answer: about 10%.** Data professionals who use AWS, Apache Spark or Snowflake earn about 10% more than people with a similar country, role, experience and skill set. US job ads that name these tools offer only 2% to 3% more. Neither number proves that learning a tool raises your pay.

**What I used:** 5,101 data professionals from four Stack Overflow surveys (2023 to 2026) and 785,741 job ads from 2023. SQL (DuckDB) for cleaning, Python for regression and forecasting, and a small dashboard for the result.

<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/pay_gap_phone_dark.png"><source media="(max-width: 600px)" srcset="docs/img/pay_gap_phone.png"><source media="(prefers-color-scheme: dark)" srcset="docs/img/pay_gap_dark.png"><img src="docs/img/pay_gap.png" width="760" alt="Pay gaps for nine skills. The Snowflake gap falls from +45% among all people to +10% among similar people, the AWS gap from +30% to +11%. SQL and Python show no clear gap, R a lower one."></picture>

*Pale bar: everyone who uses the tool against everyone who does not. Solid bar: similar people only. Thin line: the likely range (95% interval). If it touches "same pay", there may be no gap.*

## Why it matters

**If you set salaries,** use the job ads, because they show what employers offer. Take a US data engineer on the median pay of $164,100. Among US engineers, Snowflake users earn 12% more before any adjustment, which would suggest adding about $20,100. US engineer ads that name it offer about $5,000 more ($1,600 to $8,400). Start from the [pay ranges](docs/pay_ranges.md) by role, country and experience, and treat a single tool as worth a few percent.

**If you choose what to learn,** use the survey as the optimistic figure. On the median pay of a US data employee, 10% for AWS is about $15,500 a year ($8,800 to $22,400). Part of that may come from the person or the employer, not the tool.

## What I would look at in each role

| Role | Tool | Named in ads (worldwide, 2023) | Pay gap, survey | Pay gap, US ads | Clear in |
| --- | --- | ---: | ---: | ---: | --- |
| Data engineer | AWS | 38% | +12% (+7% to +18%) | +1% (-1% to +4%) | survey only |
| | or Spark | 38% | +13% (+7% to +20%) | +2% (0% to +5%) | survey only |
| | then Snowflake | 17% | +6% (+1% to +11%) | +3% (+1% to +5%) | both |
| Data scientist or ML engineer | AWS | 20% | +11% (+6% to +16%) | +4% (+1% to +7%) | both |
| | or Spark | 21% | +6% (-1% to +14%) | +4% (+1% to +7%) | ads only |
| Data analyst | SQL and Python | 57%, 34% | not clear | SQL +5%, Python +6% | ads only |

I suggest a tool when it goes with higher pay in both sources for all data roles together, and at least 15% of the ads for that role name it. "Clear in" then looks at the role alone: the 95% interval stays above zero, before any correction for testing many skills.

- **Why not Kubernetes, BigQuery or Databricks?** Their survey gaps are similar (+9%, +9% and +8%). But few ads ask for the first two, and US ads that name Databricks offer less, not more.
- **Analysts are different.** Only 6% of analyst ads name AWS. They ask for SQL, Excel (42%), Python, Tableau (29%) and Power BI (25%). Excel helps you qualify, but US analyst ads that name it offer 8% less than similar ads.
- **The 15% line is my judgement.** AWS and Spark stay the advice for engineers anywhere from 5% to 25%. At 20%, Snowflake drops out and scientists keep only Spark. At 25%, scientists keep nothing. The [decision guide](docs/decision_guide.md#what-if-the-15-rule-were-different) shows every cut-off, all 25 skills and three worked examples.

**Try it for your own profile.** Download the repository and open `docs/index.html`. It runs in the browser without a server.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/dashboard_dark.png"><img src="docs/img/dashboard.png" width="760" alt="The dashboard for a data engineer in Germany who knows Python and SQL. It suggests looking at AWS or Spark next."></picture>

## How far can you trust it?

I tried to break the main result. [Findings](docs/findings.md) has the details.

- **Other methods.** The survey gap runs from 7% (Snowflake, median) to 16% (AWS, a plain SQL comparison of matched groups).
- **Job ads.** The support is weak. After correcting for testing 25 skills, Spark is the only one of the three that is still clear. Of five stricter checks, AWS fails four, Snowflake three and Spark one. Five of 22 skills are clear in the same direction in both sources, which luck alone would give about 5% of the time.
- **Countries.** The AWS gap is above zero in all 12 countries with enough answers, but only after they borrow information from each other. Alone, only the United States shows it firmly.
- **Years.** AWS is clear in all four survey years, Snowflake in two. Spark was last asked about in 2024 (3,412 people), so its gap today is unknown.

What the data cannot tell:

- The survey is made up of Stack Overflow users who volunteered. 2,259 of the 5,101 usable answers are from 2023.
- It records that someone uses a tool, not how well. Ability, employer quality and city are missing, and each could explain part of the gap.
- Usable pay in ads exists only for the United States in 2023, and only 12% of US ads state any pay. Those ads may differ from the rest.
- Excel, Power BI and Tableau are not in the survey, so for them there is only the US ads figure.

## Three traps in the data

1. **21,781 ads are filed under Sudan.** 17,815 of them name a place in the United States, the rest name no place, and none names Sudan. I count them as US ads. Left alone, Sudan would look like a leading data market.
2. **Most advertised pay outside the US looks calculated.** 86% of it comes from one website and repeats the same dollar amounts in many countries. The dataset does not explain why. I left it out.
3. **The best forecast on past data stopped working.** For job-ad demand, a trend model cut the error by 48% in the United States on forecasts before 2025. From 2025 on it did worse than "no change" in all five countries. The published 12-week forecast is therefore "no change", with a range.

[Data quality](docs/data_quality.md) lists every problem, its size and what I did about it.

## How it works

| Step | What it does | Where |
| --- | --- | --- |
| SQL | Twelve DuckDB files turn the raw files into tested tables with one row per person, ad and skill | [sql/](sql), start with [04_survey_workers.sql](sql/04_survey_workers.sql) and [12_matched_groups.sql](sql/12_matched_groups.sql) |
| Skills | Picks 25 skills by how common they are, before looking at pay | [09_skill_selection.sql](sql/09_skill_selection.sql) |
| Models | Regression of log pay with robust errors, a correction for testing many skills, and partial pooling for small countries | [models.py](src/skillpay/models.py), [stats.py](src/skillpay/stats.py) |
| Demand | Four forecast models, chosen on one period and tested on a later one | [forecast.py](src/skillpay/forecast.py) |
| Tests | Keys, joins, simulated data with known answers, and five headline numbers calculated again from the raw files without the SQL or model code. Tests that need the raw files run in the rebuild, not in the GitHub check | [tests/](tests) |

[Method](docs/method.md) explains the statistics and every definition. [Decisions](docs/decisions.md) lists the choices that could have gone another way. The [one-page memo](docs/executive_memo.md) is the short version for a manager.

**What I would do next:** follow the same people over time. That is the best way to see whether pay changes after someone learns a tool. I would also replace the 2023 job ads with newer ones that state pay.

## Rebuild it

You need Python 3.12 or newer and about 2 GB of disk space. No account or key is required.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

This downloads the pinned files, checks their checksums, builds the database, runs the models and tests, and writes the charts, documents and dashboard. It takes about three minutes after the download. Estimates in the text are filled in from [results/](results), and the tests check that conclusions written in words still hold.

## Data and licences

Stack Overflow Developer Survey 2023-2026 (ODbL 1.0) · Data jobs dataset by Luke Barousse (Apache-2.0) · Indeed Hiring Lab Job Postings Index (CC BY 4.0) · Eurostat and World Bank (CC BY 4.0). Addresses, dates and checksums are in [data/manifest.csv](data/manifest.csv), the terms in [DATA_LICENCES.md](DATA_LICENCES.md). The code is under the [MIT licence](LICENSE).

Rahym, [github.com/RAHYM203](https://github.com/RAHYM203)
