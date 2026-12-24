# Which data skill goes with higher pay?

**AWS, Apache Spark and Snowflake: data professionals who use one of them earn about 10% more than similar people who do not.**

US job ads show a smaller gap, {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}}, and only Spark's survives a correction for testing many skills. So read 10% as the high end. For a typical US data employee the survey gap is worth {{gaps_in_dollars | skill_id=spark | survey_usd | usd}} to {{gaps_in_dollars | skill_id=aws | survey_usd | usd}} a year, the job-ad gap {{gaps_in_dollars | skill_id=snowflake | ads_usd | usd}} to {{gaps_in_dollars | skill_id=spark | ads_usd | usd}}. Both describe groups of people. Neither proves that learning the tool changes your own pay.

This is for data professionals deciding what to learn next, and for managers who set their pay.

{{chart pay_gap | Pay gaps for nine skills. The Snowflake gap falls from {{survey_skill_gaps | skill_id=snowflake | raw_gap | pct}} among all people to {{survey_skill_gaps | skill_id=snowflake | gap | pct}} among similar people, the AWS gap from {{survey_skill_gaps | skill_id=aws | raw_gap | pct}} to {{survey_skill_gaps | skill_id=aws | gap | pct}}. SQL and Python show no clear gap, R a lower one.}}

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
| Data engineer | AWS or Spark | AWS {{skill_gaps_single_role | role=engineer,skill_id=aws | gap | pct}} ({{skill_gaps_single_role | role=engineer,skill_id=aws | range}})<br>Spark {{skill_gaps_single_role | role=engineer,skill_id=spark | gap | pct}} ({{skill_gaps_single_role | role=engineer,skill_id=spark | range}}) | AWS {{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | gap | pct}}, not clear<br>Spark {{ad_gap_variants | variant=US; engineer ads only,skill_id=spark | gap | pct}}, not clear | {{demand_by_skill | country=All countries,role=engineer,skill_id=aws | share | share}}<br>{{demand_by_skill | country=All countries,role=engineer,skill_id=spark | share | share}} |
| Data scientist or ML engineer | AWS | {{skill_gaps_single_role | role=scientist,skill_id=aws | gap | pct}} ({{skill_gaps_single_role | role=scientist,skill_id=aws | range}}) | {{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | gap | pct}} ({{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | range}}) | {{demand_by_skill | country=All countries,role=scientist,skill_id=aws | share | share}} |
| Data analyst | SQL and Python; no tool for pay alone | no clear gap | SQL {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | pct}} ({{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | range}})<br>Python {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | pct}} ({{ad_gap_variants | variant=US; analyst ads only,skill_id=python | range}}) | {{demand_by_skill | country=All countries,role=analyst,skill_id=sql | share | share}}<br>{{demand_by_skill | country=All countries,role=analyst,skill_id=python | share | share}} |

For an analyst AWS is a weak choice: only {{demand_by_skill | country=All countries,role=analyst,skill_id=aws | share | share}} of analyst ads name it, and analysts alone show no clear gap for it ({{skill_gaps_single_role | role=analyst,skill_id=aws | range}}). Snowflake goes with higher pay overall, but it is not a first pick in any role: few scientist or analyst ads name it, and among engineers alone its gap is not clear once you correct for testing many skills.

Python is the odd one out. In US ads it has the largest gap of all 25 skills, {{ad_skill_gaps | skill_id=python | gap | pct}}. In the survey it has none, perhaps because {{survey_skill_gaps | skill_id=python | users | int}} of {{survey_skill_gaps | skill_id=python | n | int}} people there already use it.

Do not try to rank AWS against Spark. Their gaps cannot be told apart, so take the one that ads in your country ask for. The [decision guide](docs/decision_guide.md) has all 25 skills and three worked examples. If you set salaries, start with the [pay ranges](docs/pay_ranges.md).

**Try it for your own profile.** The dashboard asks for your country, role, experience and current skills, then suggests a next step. GitHub cannot run it, so download the repository and open `docs/index.html`.

{{chart dashboard | The dashboard for a data engineer in Germany who knows Python and SQL. It suggests looking at AWS next.}}

## How far can you trust it?

I tried to break the main result in several ways. [Findings](docs/findings.md) has the details.

- **Without a model.** A plain SQL comparison inside groups with the same country, role, experience level and year gives {{matched_gap | skill_id=aws | gap | pct}} for AWS. That is higher than the regression, partly because it ignores the other skills people have.
- **With the median, and reweighted for people who leave out their pay.** AWS stays at {{robustness | variant=Median instead of average,skill_id=aws | gap | pct}} and {{robustness | variant=Weighted by how likely people are to state pay,skill_id=aws | gap | pct}}, Snowflake at {{robustness | variant=Median instead of average,skill_id=snowflake | gap | pct}} and {{robustness | variant=Weighted by how likely people are to state pay,skill_id=snowflake | gap | pct}}.
- **In a second source.** Five of 22 skills point clearly the same way in the survey and in {{ad_skill_gaps | skill_id=aws | n | int}} US job ads; luck alone would give about {{confirmation_rule | skills_in_both_sources=22 | expected_if_unrelated | num1}}, and five or more about {{confirmation_rule | skills_in_both_sources=22 | chance_of_as_many | share}} of the time. That is weak support. AWS, Spark and Snowflake each fail at least one of four stricter checks in the ads.
- **In each country.** The AWS gap is above zero in all 12 countries with enough answers, but only after they borrow information from each other. Alone, only the United States shows it firmly.
- **Over time.** AWS is clear in each of the four survey years, Snowflake in only two. Spark was last asked about in 2024, so its gap today is unknown.

## Three traps in the data

1. **The job ads put {{audit_ads_overview | item=Filed under Sudan, moved to United States | n | int}} US jobs in Sudan.** The country column holds the search location, and not one of these ads names a place in Sudan. Left alone, Sudan would look like a leading data market.
2. **Most advertised pay outside the US is not an offer.** {{audit_ads_pay_outside_us | area=Outside the United States | share_from_ai_jobs | share}} of it comes from one website and repeats the same dollar amounts in many countries. I left it out.
3. **The forecast that won on past data lost later.** For job-ad demand, a trend model cut the error by {{forecast_backtest | country=US,model=recent trend | change_before | abs}} in the United States on forecasts before 2025. From 2025 on it was {{forecast_backtest | country=US,model=recent trend | change_after | abs}} worse than assuming no change, and it lost in the other four countries too. The published 12-week forecast is therefore "no change", with a range.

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
