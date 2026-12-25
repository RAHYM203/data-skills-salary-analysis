# Findings

Five findings, each with one chart. "Gap" always means an average difference between groups of people or ads. It is not the effect of learning a skill. Pay is in June 2026 US dollars and brackets hold 95% intervals, the likely range.

1. [The raw gaps shrink to about 10%](#1-the-raw-gaps-shrink-to-about-10)
2. [US job ads point the same way, but weakly](#2-us-job-ads-point-the-same-way-but-weakly)
3. [SQL and Python lead demand, without a clear gap in the survey](#3-sql-and-python-lead-demand-without-a-clear-gap-in-the-survey)
4. [The gap looks similar everywhere, but few countries can show it alone](#4-the-gap-looks-similar-everywhere-but-few-countries-can-show-it-alone)
5. [Demand is lower than a year ago outside the US](#5-demand-is-lower-than-a-year-ago-outside-the-us)

## 1. The raw gaps shrink to about 10%

{{chart pay_gap | Raw gap and gap among similar people for nine skills}}

*How to read this: pale bars compare all users with all others, solid bars compare similar people, and the thin line is the likely range.*

| Skill | Raw gap | Adjusted gap | 95% interval | Users | People |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS | {{survey_skill_gaps | skill_id=aws | raw_gap | pct1}} | {{survey_skill_gaps | skill_id=aws | gap | pct1}} | {{survey_skill_gaps | skill_id=aws | ci}} | {{survey_skill_gaps | skill_id=aws | users | int}} | {{survey_skill_gaps | skill_id=aws | n | int}} |
| Apache Spark (asked 2023-2024) | {{survey_skill_gaps | skill_id=spark | raw_gap | pct1}} | {{survey_skill_gaps | skill_id=spark | gap | pct1}} | {{survey_skill_gaps | skill_id=spark | ci}} | {{survey_skill_gaps | skill_id=spark | users | int}} | {{survey_skill_gaps | skill_id=spark | n | int}} |
| Snowflake | {{survey_skill_gaps | skill_id=snowflake | raw_gap | pct1}} | {{survey_skill_gaps | skill_id=snowflake | gap | pct1}} | {{survey_skill_gaps | skill_id=snowflake | ci}} | {{survey_skill_gaps | skill_id=snowflake | users | int}} | {{survey_skill_gaps | skill_id=snowflake | n | int}} |

What sits behind the raw gap differs by skill. For Snowflake it is mostly country: the tool is common in the United States, where pay is highest. Inside the United States its raw gap is {{offer_example | skill_id=snowflake | raw_gap_us | abs}}, not {{survey_skill_gaps | skill_id=snowflake | raw_gap | abs}}. For AWS no single thing dominates: country, role and employer, experience and the other skills each take off a few points. Spark is the other way round, because many of its users live in lower-paid countries, which hides part of the gap. [Method](method.md#from-raw-to-adjusted) shows the steps.

All three gaps survive the correction for testing 22 skills. None is clearly larger than another: AWS minus Snowflake is {{top_skill_differences | first=aws,second=snowflake | difference | pct1}} ({{top_skill_differences | first=aws,second=snowflake | ci}}).

### Does it depend on how it is measured?

{{chart robustness | The gaps for AWS, Spark and Snowflake under ten checks. AWS stays clear in all of them, Snowflake is not clear in 2025 or 2026 alone.}}

*How to read this: each row repeats the calculation in another way. A bar whose thin line stays right of "same pay" is still clear.*

The size moves, the direction does not. Matched groups give the largest figures because they do not take the other skills into account. The median gives Snowflake its lowest, {{robustness | variant=Median instead of average,skill_id=snowflake | gap | pct1}} ({{robustness | variant=Median instead of average,skill_id=snowflake | ci}}), so a few very high salaries push its average up.

Snowflake does fail in two smaller samples: 2025 alone ({{robustness | variant=2025 only,skill_id=snowflake | ci}}) and 2026 alone ({{robustness | variant=2026 only,skill_id=snowflake | ci}}). AWS is clear in each of the four years.

All checks for every skill are in [robustness.csv](../results/robustness.csv). Pay levels may move differently in each country, so I also gave every country its own level per year ({{robustness | variant=Own pay level for each country and year,skill_id=aws | gap | pct1}} for AWS) and per role ({{robustness | variant=Own pay level for each country and role,skill_id=aws | gap | pct1}}). Grouping the errors by country widens the AWS range a little ({{robustness | variant=Errors grouped by country,skill_id=aws | ci}}). None of this changes the picture for AWS, Spark or Snowflake.

Two other checks matter for reading the size. Without the controls for role, company size and work setting the AWS gap rises to {{robustness | variant=Without controls for role; company size and work setting,skill_id=aws | gap | pct1}}: if a tool helps people into better-paid roles or companies, the main figure leaves that part out. And adding industry and management role lowers it to {{robustness | variant=Same people, with industry and manager controls,skill_id=aws | gap | pct1}}.

**Confidence.** High that a gap exists among survey respondents for AWS, and for Spark in 2023-2024; medium for Snowflake. Medium for the size of all three.

Results: [survey_skill_gaps.csv](../results/survey_skill_gaps.csv), [robustness.csv](../results/robustness.csv), [matched_gap.csv](../results/matched_gap.csv)

## 2. US job ads point the same way, but weakly

{{chart survey_vs_ads | Pay gaps in the survey and in US job ads for eight skills. AWS is {{survey_skill_gaps | skill_id=aws | gap | pct}} in the survey and {{ad_skill_gaps | skill_id=aws | gap | pct}} in ads.}}

*How to read this: the same skills in two separate sources. Violet is higher pay, gold is lower pay, grey is not clear.*

The ads are {{ad_skill_gaps | skill_id=aws | n | int}} US data-job ads from 2023 in which the employer states yearly pay. AWS, Spark, Snowflake and BigQuery go with higher pay in both sources, and R with lower pay in both. For AWS the ads show {{ad_skill_gaps | skill_id=aws | gap | pct1}} ({{ad_skill_gaps | skill_id=aws | ci}}), for Spark {{ad_skill_gaps | skill_id=spark | gap | pct1}} ({{ad_skill_gaps | skill_id=spark | ci}}) and for Snowflake {{ad_skill_gaps | skill_id=snowflake | gap | pct1}} ({{ad_skill_gaps | skill_id=snowflake | ci}}).

Is that agreement worth much? {{confirmation_rule | skills_in_both_sources=22 | clear_in_survey | int}} of 22 skills have a clear gap in the survey and {{confirmation_rule | skills_in_both_sources=22 | clear_in_ads | int}} in the ads. {{confirmation_rule | skills_in_both_sources=22 | confirmed | int}} of them are clear in the same direction. If the two lists were unrelated, about {{confirmation_rule | skills_in_both_sources=22 | expected_if_unrelated | num1}} would still match, and {{confirmation_rule | skills_in_both_sources=22 | confirmed | int}} or more would do so {{confirmation_rule | skills_in_both_sources=22 | chance_of_as_many | share}} of the time (100,000 random shuffles). That is borderline. Against five stricter checks AWS fails four, Snowflake three and Spark one:

| Check on the ads | AWS | Spark | Snowflake |
| --- | ---: | ---: | ---: |
| Main ads model | {{ad_skill_gaps | skill_id=aws | gap | pct1}} ({{ad_skill_gaps | skill_id=aws | ci}}) | {{ad_skill_gaps | skill_id=spark | gap | pct1}} ({{ad_skill_gaps | skill_id=spark | ci}}) | {{ad_skill_gaps | skill_id=snowflake | gap | pct1}} ({{ad_skill_gaps | skill_id=snowflake | ci}}) |
| Clear after correcting for 25 skills? | no | yes | no |
| One ad per company, title and pay | {{ad_gap_variants | variant=US; one ad per company, title and pay,skill_id=aws | gap | pct1}} ({{ad_gap_variants | variant=US; one ad per company, title and pay,skill_id=aws | ci}}) | {{ad_gap_variants | variant=US; one ad per company, title and pay,skill_id=spark | gap | pct1}} ({{ad_gap_variants | variant=US; one ad per company, title and pay,skill_id=spark | ci}}) | {{ad_gap_variants | variant=US; one ad per company, title and pay,skill_id=snowflake | gap | pct1}} ({{ad_gap_variants | variant=US; one ad per company, title and pay,skill_id=snowflake | ci}}) |
| Hourly jobs added | {{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=aws | gap | pct1}} ({{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=aws | ci}}) | {{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=spark | gap | pct1}} ({{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=spark | ci}}) | {{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=snowflake | gap | pct1}} ({{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=snowflake | ci}}) |
| Only companies with two or more ads ({{ad_gap_variants | variant=US; companies with two or more ads,skill_id=aws | n | int}}) | {{ad_gap_variants | variant=US; companies with two or more ads,skill_id=aws | gap | pct1}} ({{ad_gap_variants | variant=US; companies with two or more ads,skill_id=aws | ci}}) | {{ad_gap_variants | variant=US; companies with two or more ads,skill_id=spark | gap | pct1}} ({{ad_gap_variants | variant=US; companies with two or more ads,skill_id=spark | ci}}) | {{ad_gap_variants | variant=US; companies with two or more ads,skill_id=snowflake | gap | pct1}} ({{ad_gap_variants | variant=US; companies with two or more ads,skill_id=snowflake | ci}}) |
| The same ads, compared within each company | {{ad_gap_variants | variant=US; ads compared within the same company,skill_id=aws | gap | pct1}} ({{ad_gap_variants | variant=US; ads compared within the same company,skill_id=aws | ci}}) | {{ad_gap_variants | variant=US; ads compared within the same company,skill_id=spark | gap | pct1}} ({{ad_gap_variants | variant=US; ads compared within the same company,skill_id=spark | ci}}) | {{ad_gap_variants | variant=US; ads compared within the same company,skill_id=snowflake | gap | pct1}} ({{ad_gap_variants | variant=US; ads compared within the same company,skill_id=snowflake | ci}}) |

The last two rows use the same ads: first compared with everybody, then only within their own company. Spark falls from {{ad_gap_variants | variant=US; companies with two or more ads,skill_id=spark | gap | pct1}} to {{ad_gap_variants | variant=US; ads compared within the same company,skill_id=spark | gap | pct1}}, which suggests that part of its ad gap is about which companies use it. AWS hardly moves.

Why are the ads so much lower? Country is not the reason: US respondents alone show {{source_comparison | skill_id=aws | survey_us_gap | pct1}} for AWS ({{source_comparison | skill_id=aws | ci survey_us_}}). Three explanations remain, and this data cannot separate them. An ad lists the tools of a whole team. Its pay is a range set for the job, while survey pay includes bonuses and shares. And people who use these tools may be stronger in ways the survey does not record. If the last one is true, the ad figure is closer to what the tool is worth.

The two sources disagree on one skill, Databricks: US respondents show {{source_comparison | skill_id=databricks | survey_us_gap | pct1}} ({{source_comparison | skill_id=databricks | ci survey_us_}}) and US ads {{ad_skill_gaps | skill_id=databricks | gap | pct1}} ({{ad_skill_gaps | skill_id=databricks | ci}}). It gets no clear answer. This comparison uses US respondents only, because the ads are from the US.

Python looks like a second case and is not. Its ad gap is {{ad_skill_gaps | skill_id=python | gap | pct1}} ({{ad_skill_gaps | skill_id=python | ci}}), and the survey shows {{survey_skill_gaps | skill_id=python | gap | pct1}} worldwide. Among US respondents, though, it is {{source_comparison | skill_id=python | survey_us_gap | pct1}} ({{source_comparison | skill_id=python | ci survey_us_}}), a range wide enough to include the ad figure. The survey can neither confirm nor reject it. Who is hiring matters here: among companies with two or more ads the gap is {{ad_gap_variants | variant=US; companies with two or more ads,skill_id=python | gap | pct1}}, and within the same company {{ad_gap_variants | variant=US; ads compared within the same company,skill_id=python | gap | pct1}} ({{ad_gap_variants | variant=US; ads compared within the same company,skill_id=python | ci}}).

**Confidence.** Medium for the direction, low for the size: this is one country and one year.

Results: [source_comparison.csv](../results/source_comparison.csv), [ad_gap_variants.csv](../results/ad_gap_variants.csv)

## 3. SQL and Python lead demand, without a clear gap in the survey

{{chart demand_and_pay | Share of data-job ads and pay gap for nine skills. SQL is in {{decision_guide | skill_id=sql | demand_share | share}} of ads and shows no clear pay gap.}}

*How to read this: the left side shows how often ads name a skill, the right side the pay gap among similar people.*

SQL is in {{decision_guide | skill_id=sql | demand_share | share}} and Python in {{decision_guide | skill_id=python | demand_share | share}} of {{demand_by_skill | country=All countries,role=all,skill_id=sql | ads | int}} data-job ads worldwide. Neither shows a clear gap in the survey: SQL {{survey_skill_gaps | skill_id=sql | gap | pct1}} ({{survey_skill_gaps | skill_id=sql | ci}}), Python {{survey_skill_gaps | skill_id=python | gap | pct1}} ({{survey_skill_gaps | skill_id=python | ci}}).

Job ads cover a wider range of work, and there both do. Python has the largest gap of all 25 skills in US ads, {{ad_skill_gaps | skill_id=python | gap | pct1}} ({{ad_skill_gaps | skill_id=python | ci}}), and SQL has {{ad_skill_gaps | skill_id=sql | gap | pct1}}. Excel goes with {{ad_skill_gaps | skill_id=excel | gap | pct1}} ({{ad_skill_gaps | skill_id=excel | ci}}), most likely because it marks less technical jobs, although that could not be tested.

**Confidence.** High for demand in 2023. Low for the size of any Python or SQL gap, because only the ads show one.

Results: [demand_by_skill.csv](../results/demand_by_skill.csv), [decision_guide.csv](../results/decision_guide.csv)

## 4. The gap looks similar everywhere, but few countries can show it alone

{{chart aws_by_country | The AWS gap in 12 countries, from {{skill_gaps_by_group | skill_id=aws,country=Italy,role=all,experience=all | gap | pct}} in Italy to {{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | gap | pct}} in Poland. Only the United States shows it firmly on its own data.}}

*How to read this: each bar borrows information from the other countries. "Alone?" says whether that country's own answers show the gap. "Weakly" means yes, until you correct for testing 12 countries.*

The model finds little difference between countries. AWS runs from {{skill_gaps_by_group | skill_id=aws,country=Italy,role=all,experience=all | gap | pct1}} in Italy ({{skill_gaps_by_group | skill_id=aws,country=Italy,role=all,experience=all | ci}}) to {{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | gap | pct1}} in Poland ({{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | ci}}), and the two ranges overlap almost completely. That is partly how the model works: small countries are pulled towards the average. On their own answers, three countries show a gap: the United States {{skill_gaps_single_country | country=United States,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=United States,skill_id=aws | ci}}), Germany {{skill_gaps_single_country | country=Germany,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=Germany,skill_id=aws | ci}}) and the United Kingdom {{skill_gaps_single_country | country=United Kingdom,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=United Kingdom,skill_id=aws | ci}}). India alone shows {{skill_gaps_single_country | country=India,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=India,skill_id=aws | ci}}), which rules nothing in or out.

Roles do not differ clearly either. The next table uses each role's own answers, and none of 15 comparisons between roles is clear after correction ([role_differences.csv](../results/role_differences.csv)):

{{block roles}}

What really separates the roles is demand. Only {{demand_by_skill | country=All countries,role=analyst,skill_id=aws | share | share}} of analyst ads name AWS, against {{demand_by_skill | country=All countries,role=engineer,skill_id=aws | share | share}} of engineer ads, and that is what the [advice per role](decision_guide.md#which-tool-for-which-role) is based on. The large analyst figures for Snowflake and BigQuery rest on {{skill_gaps_single_role | role=analyst,skill_id=snowflake | users | int}} and {{skill_gaps_single_role | role=analyst,skill_id=bigquery | users | int}} people.

<details><summary>AWS in each country, with demand and trend</summary>

{{block countries}}

"No index" means that Indeed publishes no data-job index for that country. The last column compares the four weeks to 29 November 2026 with the same weeks a year earlier. Under 5% counts as "about the same", 5% to 10% as "slightly".

</details>

<details><summary>Spark, Snowflake, BigQuery and Kubernetes in each country</summary>

{{block countries_other}}

</details>

<details><summary>Pay gaps in US ads for each role</summary>

{{block ads_by_role}}

</details>

A separate model on {{data_role_interaction | skill_id=aws | n_all | int}} people in all technical roles finds an AWS gap of {{data_role_interaction | skill_id=aws | others_gap | pct1}} outside data work too, so the pattern is not special to data jobs.

**Confidence.** Medium for countries, because the figures assume that countries resemble each other. High that engineers and scientists each show the AWS gap; low for any difference between roles.

Results: [skill_gaps_by_group.csv](../results/skill_gaps_by_group.csv), [skill_gaps_single_country.csv](../results/skill_gaps_single_country.csv), [skill_gaps_single_role.csv](../results/skill_gaps_single_role.csv)

## 5. Demand is lower than a year ago outside the US

{{chart demand_trend | Weekly index of data and analytics job ads since 2023 for five countries. Change in a year: Germany {{demand_trend | country=DE | change_52w | pct}}, Australia {{demand_trend | country=AU | change_52w | pct}}, United States {{demand_trend | country=US | change_52w | pct}}.}}

*How to read this: 100 is the level of February 2020. The line shows change over time, not how many jobs there are, so heights cannot be compared between countries.*

Over a year the index for data and analytics jobs moved by {{demand_trend | country=DE | change_52w | pct1}} in Germany, {{demand_trend | country=AU | change_52w | pct1}} in Australia, {{demand_trend | country=GB | change_52w | pct1}} in the United Kingdom, {{demand_trend | country=CA | change_52w | pct1}} in Canada and {{demand_trend | country=US | change_52w | pct1}} in the United States. These compare four-week averages. The last week alone would say {{demand_trend | country=DE | change_52w_last_week | pct}} for Germany and a 13-week average {{demand_trend | country=DE | change_52w_13_week_average | pct}}.

The 12-week forecast is "no change" in all five countries. For Germany that means about {{forecast | country=DE,horizon=12 | forecast | num1}} in mid-February 2027, with a likely range of {{forecast | country=DE,horizon=12 | low95 | num1}} to {{forecast | country=DE,horizon=12 | high95 | num1}}.

That is not for lack of trying. Three models competed with "no change". On forecasts that ended before 2025, a simple trend had the lowest error of the three in every country, far below "no change" in four of them. On forecasts from 2025 on, it lost everywhere. Its error was higher in all five countries. How sure that is, I cannot say: the later period holds 43 overlapping forecasts per country, which amounts to only a few independent ones.

{{block backtest}}

The trend model did well while the market fell steadily in 2022 and 2023, and it kept drawing that line after the fall had slowed.

**Confidence.** High that Germany is lower, medium for Australia (a jumpy, often revised series) and the United Kingdom, low for Canada. The index covers the whole occupation, so it says nothing about single skills.

Results: [demand_trend.csv](../results/demand_trend.csv), [forecast_backtest.csv](../results/forecast_backtest.csv)
