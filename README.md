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

| Role | Tool | Named in ads (worldwide, 2023) | Pay gap, survey | Pay gap, US ads |
| --- | --- | ---: | ---: | ---: |
| Data engineer | AWS | 38% | +12% | +1% (not clear) |
| | or Spark | 38% | +13% | +2% (not clear) |
| | then Snowflake | 17% | +6% | +3% |
| Data scientist or ML engineer | AWS | 20% | +11% | +4% |
| | or Spark | 21% | +6% (not clear) | +4% |
| Data analyst | SQL and Python | 57%, 34% | not clear | SQL +5%, Python +6% |

"Not clear" means that the 95% interval for that role includes zero. The intervals are in the [decision guide](docs/decision_guide.md#which-tool-for-which-role), and they are not corrected for testing many skills.

I suggest a tool when it goes with higher pay in both sources for all data roles together, and at least 15% of the ads for that role name it.

Kubernetes, BigQuery and Databricks have similar survey gaps. I leave them out because few ads ask for the first two, and US ads that name Databricks offer less. Analysts are different: only 6% of their ads name AWS. The 15% line is my judgement, and moving it changes the advice for Snowflake and for scientists. The [decision guide](docs/decision_guide.md) shows other cut-offs, all 25 skills and three worked examples.

**Try it for your own profile.** Download the repository and open `docs/index.html`. It runs in the browser without a server.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/dashboard_dark.png"><img src="docs/img/dashboard.png" width="760" alt="The dashboard for a data engineer in Germany who knows Python and SQL. It suggests looking at AWS or Spark next."></picture>

## How far can you trust it?

- **The survey gap holds up.** It runs from 7% to 16% depending on tool and method. AWS is clear in all four years, Snowflake in only two. Spark was last asked about in 2024.
- **The job ads are weak support.** After correcting for testing 25 skills, only Spark of the three is still clear. AWS fails four of five stricter checks. Usable pay exists only for US ads from 2023, and 12% of US ads state any pay. Those ads may differ from the rest.
- **Countries need help from each other.** Alone, only the United States shows the AWS gap firmly.
- **The people are volunteers.** They are Stack Overflow users, and 2,259 of the 5,101 answers are from 2023. The survey says that someone uses a tool, not how well. It does not record ability, employer quality or city, and each could explain part of the gap.
- **Three analyst tools are missing from the survey.** For Excel, Power BI and Tableau there is only the US ads figure.

[Findings](docs/findings.md) has every check.

## Three traps in the data

1. **21,781 ads are filed under Sudan.** Most name a US place and none names Sudan, so I count them as US ads.
2. **Most advertised pay outside the US looks calculated.** 86% comes from one website that repeats the same dollar amounts in many countries. I left it out.
3. **The best demand forecast stopped working.** A trend model beat "no change" before 2025 in most countries and lost in all five afterwards. I publish "no change", with a range.

[Data quality](docs/data_quality.md) lists every problem and what I did about it.

## Where to look in the code

- **SQL:** [04_survey_workers.sql](sql/04_survey_workers.sql) cleans the survey, and [12_matched_groups.sql](sql/12_matched_groups.sql) checks the main result without a model.
- **Python:** [models.py](src/skillpay/models.py) for the regressions, [forecast.py](src/skillpay/forecast.py) for demand, [tests/](tests) for the checks.
- **Reading:** the [one-page memo](docs/executive_memo.md), the [method](docs/method.md), and the [decisions](docs/decisions.md) that could have gone another way.

**Next, I would** follow the same people over time. That is the best way to see whether pay changes after someone learns a tool.

## Rebuild it

You need Python 3.12 or newer and about 2 GB of disk space. No account or key is required.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

This downloads the pinned files, checks their checksums, builds the database, runs the models and tests, and writes the charts, documents and dashboard. It takes about three minutes after the download.

## Data and licences

Stack Overflow Developer Survey 2023-2026 (ODbL 1.0) · Data jobs dataset by Luke Barousse (Apache-2.0) · Indeed Hiring Lab Job Postings Index (CC BY 4.0) · Eurostat and World Bank (CC BY 4.0). Addresses, dates and checksums are in [data/manifest.csv](data/manifest.csv), the terms in [DATA_LICENCES.md](DATA_LICENCES.md). The code is under the [MIT licence](LICENSE).

Rahym, [github.com/RAHYM203](https://github.com/RAHYM203)
