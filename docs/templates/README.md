# Which data skill goes with higher pay?

**Data professionals who use AWS, Apache Spark or Snowflake earn about 10% more than similar people who do not.** The figure comes from {{survey_skill_gaps | skill_id=aws | n | int}} answers to the Stack Overflow survey, 2023 to 2026 ({{survey_skill_gaps | skill_id=spark | n | int}} for Spark, which was last asked about in 2024). US job ads that name these tools offer only {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}} more.

Which figure should you use?

- **You set pay:** the ads. They show offers, which is what you decide. Treat one of these tools as worth 2% to 3%, not 10%.
- **You choose what to learn:** the survey, as the optimistic figure. For a typical US data employee it comes to about {{gaps_in_dollars | skill_id=spark | survey_usd | usd}} to {{gaps_in_dollars | skill_id=aws | survey_usd | usd}} a year, and part of that may be about the person or the employer.

Neither figure proves that learning a tool changes your own pay.

{{chart pay_gap | Pay gaps for nine skills. The Snowflake gap falls from {{survey_skill_gaps | skill_id=snowflake | raw_gap | pct}} among all people to {{survey_skill_gaps | skill_id=snowflake | gap | pct}} among similar people, the AWS gap from {{survey_skill_gaps | skill_id=aws | raw_gap | pct}} to {{survey_skill_gaps | skill_id=aws | gap | pct}}. SQL and Python show no clear gap, R a lower one.}}

*How to read this: the pale bar compares everybody who uses a tool with everybody who does not. The solid bar compares only similar people. The thin line is the likely range; where it touches "same pay", there may be no gap at all.*

| Term | In everyday words |
| --- | --- |
| Raw gap | Pay of all users against all non-users, averaged so that a few huge salaries count less. Snowflake is popular in the United States, where pay is high, so its raw gap is mostly geography. |
| Adjusted gap | The gap that is left after accounting for country, role, experience, education, company size and other skills. In short: similar people compared. When this page quotes the survey, it means this gap. |
| 95% interval | The likely range. A small group gives a wide range, and a range that includes zero means the gap is not clear. |

## What to do with it

Pick a tool that goes with higher pay in both sources and that at least 15% of the job ads for your role name.

| If you are a | Look at | Ads for the role that name it (worldwide, 2023) | Survey pay gap in the role | US ads pay gap in the role | Support |
| --- | --- | ---: | ---: | ---: | --- |
| Data engineer | AWS | {{demand_by_skill | country=All countries,role=engineer,skill_id=aws | share | share}} | {{skill_gaps_single_role | role=engineer,skill_id=aws | gap | pct}} ({{skill_gaps_single_role | role=engineer,skill_id=aws | range}}) | {{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | gap | pct}} ({{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | range}}) | survey only |
| | or Spark | {{demand_by_skill | country=All countries,role=engineer,skill_id=spark | share | share}} | {{skill_gaps_single_role | role=engineer,skill_id=spark | gap | pct}} ({{skill_gaps_single_role | role=engineer,skill_id=spark | range}}) | {{ad_gap_variants | variant=US; engineer ads only,skill_id=spark | gap | pct}} ({{ad_gap_variants | variant=US; engineer ads only,skill_id=spark | range}}) | survey only |
| | then Snowflake | {{demand_by_skill | country=All countries,role=engineer,skill_id=snowflake | share | share}} | {{skill_gaps_single_role | role=engineer,skill_id=snowflake | gap | pct}} ({{skill_gaps_single_role | role=engineer,skill_id=snowflake | range}}) | {{ad_gap_variants | variant=US; engineer ads only,skill_id=snowflake | gap | pct}} ({{ad_gap_variants | variant=US; engineer ads only,skill_id=snowflake | range}}) | both |
| Data scientist or ML engineer | AWS | {{demand_by_skill | country=All countries,role=scientist,skill_id=aws | share | share}} | {{skill_gaps_single_role | role=scientist,skill_id=aws | gap | pct}} ({{skill_gaps_single_role | role=scientist,skill_id=aws | range}}) | {{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | gap | pct}} ({{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | range}}) | both |
| | or Spark | {{demand_by_skill | country=All countries,role=scientist,skill_id=spark | share | share}} | {{skill_gaps_single_role | role=scientist,skill_id=spark | gap | pct}} ({{skill_gaps_single_role | role=scientist,skill_id=spark | range}}) | {{ad_gap_variants | variant=US; scientist ads only,skill_id=spark | gap | pct}} ({{ad_gap_variants | variant=US; scientist ads only,skill_id=spark | range}}) | ads only |
| Data analyst | SQL and Python | {{demand_by_skill | country=All countries,role=analyst,skill_id=sql | share | share}}, {{demand_by_skill | country=All countries,role=analyst,skill_id=python | share | share}} | not clear | SQL {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | pct}}, Python {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | pct}} | ads only |

"Support" says which source shows a clear gap within that role alone. Analyst ads also ask for Excel ({{demand_by_skill | country=All countries,role=analyst,skill_id=excel | share | share}}), Tableau ({{demand_by_skill | country=All countries,role=analyst,skill_id=tableau | share | share}}) and Power BI ({{demand_by_skill | country=All countries,role=analyst,skill_id=powerbi | share | share}}). The pay differs: US analyst ads that name Tableau offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=tableau | gap | abs}} more than similar ads, and those that name Excel {{ad_gap_variants | variant=US; analyst ads only,skill_id=excel | gap | abs}} less. Excel is a way to qualify, not to earn more.

The advice differs by role because demand clearly does. Only {{demand_by_skill | country=All countries,role=analyst,skill_id=aws | share | share}} of analyst ads name AWS. Whether the pay gap differs as well, this sample is too small to say: for AWS, engineers against analysts is {{role_differences | skill_id=aws,first=engineer,second=analyst | difference | pct}} ({{role_differences | skill_id=aws,first=engineer,second=analyst | range}}).

The 15% rule is my judgement. AWS and Spark stay the advice for engineers at any cut-off from 5% to 25%. For Snowflake and for data scientists it matters: at 20% Snowflake drops out and scientists keep only Spark, at 25% they keep nothing ([all cut-offs](docs/decision_guide.md#what-if-the-15-rule-were-different)).

If you set salaries, start from the [pay ranges](docs/pay_ranges.md) by role, country and experience. Do not pay {{survey_skill_gaps | skill_id=snowflake | raw_gap | abs}} extra for Snowflake because a salary table shows it. The [decision guide](docs/decision_guide.md) has all 25 skills and three worked examples.

**Try it for your own profile.** The dashboard asks for your country, role, experience and current skills, then suggests a next step. It is not published online. Download the repository and open `docs/index.html`, which runs without a server.

{{chart dashboard | The dashboard for a data engineer in Germany who knows Python and SQL. It suggests looking at AWS or Spark next.}}

## How far can you trust it?

I tried to break the main result. [Findings](docs/findings.md) has the details.

- **Other methods.** Depending on the tool and the method, the survey gap runs from {{robustness | variant=Median instead of average,skill_id=snowflake | gap | abs}} (Snowflake, median) to {{matched_gap | skill_id=aws | gap | abs}} (AWS, a plain SQL comparison of matched groups).
- **A second source.** Five of 22 skills are clear in the same direction in the survey and in {{ad_skill_gaps | skill_id=aws | n | int}} US job ads. Luck alone gives five or more about {{confirmation_rule | skills_in_both_sources=22 | chance_of_as_many | share}} of the time, so this is weak support. Of five stricter checks on the ads, AWS fails four, Snowflake three and Spark one.
- **Each country.** The AWS gap is above zero in all 12 countries with enough answers, but only after they borrow information from each other. Alone, only the United States shows it firmly.
- **Each year.** AWS is clear in all four survey years, Snowflake in two. Spark was last asked about in 2024 ({{survey_skill_gaps | skill_id=spark | n | int}} people), so its gap today is unknown.

## Three traps in the data

1. **{{audit_ads_overview | item=Filed under Sudan, moved to United States | n | int}} ads are filed under Sudan.** {{audit_ads_place_check | filed_under=Sudan | names_us_place | int}} of them name a place in the United States, the rest name no place, and none names Sudan. I count them as US ads. Left alone, Sudan would look like a leading data market.
2. **Most advertised pay outside the US looks calculated.** {{audit_ads_pay_outside_us | area=Outside the United States | share_from_ai_jobs | share}} of it comes from one website and repeats the same dollar amounts in many countries. The dataset does not explain why. I left it out.
3. **The best forecast on past data stopped working.** For job-ad demand, a trend model cut the error by {{forecast_backtest | country=US,model=recent trend | change_before | abs}} in the United States on forecasts before 2025. From 2025 on it did worse than "no change" in all five countries. The published 12-week forecast is therefore "no change", with a range.

[Data quality](docs/data_quality.md) lists every problem, its size and what I did about it.

## How it was built

| Step | What it does | Where |
| --- | --- | --- |
| SQL | Twelve DuckDB files turn four survey years and {{audit_ads_overview | item=All ads | n | int}} job ads into tested tables with one row per person, ad and skill | [sql/](sql), start with [04_survey_workers.sql](sql/04_survey_workers.sql) and [12_matched_groups.sql](sql/12_matched_groups.sql) |
| Skills | 25 skills chosen by how common they are, before pay was looked at | [sql/09_skill_selection.sql](sql/09_skill_selection.sql) |
| Models | Regression of log pay with robust errors, correction for testing many skills, partial pooling for small countries | [models.py](src/skillpay/models.py), [stats.py](src/skillpay/stats.py) |
| Demand | Four forecast models, chosen on one period and tested on a later one | [forecast.py](src/skillpay/forecast.py) |
| Tests | Unique keys, joins, a small sample with known answers, simulated data, and five headline numbers calculated a second time from the raw files, without the SQL or model code. Tests that need the raw files run in the rebuild, not in the GitHub check | [tests/](tests) |

[Method](docs/method.md) explains the data model, the statistics and every definition. [Decisions](docs/decisions.md) lists the choices that could have gone another way.

## Limits

- The survey answers come from Stack Overflow users who volunteered, not from a random sample. {{audit_survey_funnel | survey_year=2023 | usable | int}} of the {{survey_skill_gaps | skill_id=aws | n | int}} usable answers are from 2023.
- The survey records that someone uses a tool, not how well. Ability, employer quality and city are missing and could explain part of the gap.
- Usable pay in job ads exists only for the United States in 2023, and only {{audit_ads_pay_by_country | country=United States | share_with_pay | share}} of US ads state any pay. Those ads may differ from the rest. The share of ads that name a skill is from 2023 as well.
- Excel, Power BI and Tableau are not in the survey, so for them there is only the US ads figure.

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
