# Findings

Five findings, each with one chart. "Gap" always means an average difference between groups of people or ads. It is not the effect of learning a skill. Pay is in June 2026 US dollars and brackets hold 95% intervals, the likely range.

1. [The raw gaps shrink to about 10%](#1-the-raw-gaps-shrink-to-about-10)
2. [US job ads point the same way, but weakly](#2-us-job-ads-point-the-same-way-but-weakly)
3. [SQL and Python lead demand, without a clear gap in the survey](#3-sql-and-python-lead-demand-without-a-clear-gap-in-the-survey)
4. [The gap looks similar everywhere, but few countries can show it alone](#4-the-gap-looks-similar-everywhere-but-few-countries-can-show-it-alone)
5. [Demand is lower than a year ago outside the US](#5-demand-is-lower-than-a-year-ago-outside-the-us)

## 1. The raw gaps shrink to about 10%

<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="img/pay_gap_phone_dark.png"><source media="(max-width: 600px)" srcset="img/pay_gap_phone.png"><source media="(prefers-color-scheme: dark)" srcset="img/pay_gap_dark.png"><img src="img/pay_gap.png" width="760" alt="Raw gap and gap among similar people for nine skills"></picture>

*How to read this: pale bars compare all users with all others, solid bars compare similar people, and the thin line is the likely range.*

| Skill | Raw gap | Adjusted gap | 95% interval | Users | People |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS | +30.4% | +10.8% | +7.5% to +14.3% | 2,350 | 5,101 |
| Apache Spark (asked 2023-2024) | +16.4% | +10.3% | +5.9% to +14.9% | 889 | 3,412 |
| Snowflake | +44.9% | +10.0% | +5.9% to +14.2% | 704 | 5,101 |

What sits behind the raw gap differs by skill. For Snowflake it is mostly country: the tool is common in the United States, where pay is highest. Inside the United States its raw gap is 15%, not 45%. For AWS no single thing dominates: country, role and employer, experience and the other skills each take off a few points. Spark is the other way round, because many of its users live in lower-paid countries, which hides part of the gap. [Method](method.md#from-raw-to-adjusted) shows the steps.

All three gaps survive the correction for testing 22 skills. None is clearly larger than another: AWS minus Snowflake is +0.7% (-4.4% to +6.2%).

### Does it depend on how it is measured?

<picture><source media="(prefers-color-scheme: dark)" srcset="img/robustness_dark.png"><img src="img/robustness.png" width="760" alt="The gaps for AWS, Spark and Snowflake under ten checks. AWS stays clear in all of them, Snowflake is not clear in 2025 or 2026 alone."></picture>

*How to read this: each row repeats the calculation in another way. A bar whose thin line stays right of "same pay" is still clear.*

The size moves, the direction does not. Matched groups give the largest figures because they do not take the other skills into account. The median gives Snowflake its lowest, +7.1% (+3.5% to +10.8%), so a few very high salaries push its average up.

Snowflake does fail in two smaller samples: 2025 alone (-0.6% to +20.4%) and 2026 alone (-2.4% to +28.2%). AWS is clear in each of the four years.

All checks for every skill are in [robustness.csv](../results/robustness.csv). Pay levels may move differently in each country, so I also gave every country its own level per year (+10.9% for AWS) and per role (+10.8%). Grouping the errors by country widens the AWS range a little (+6.6% to +15.2%). None of this changes the picture for AWS, Spark or Snowflake.

Two other checks matter for reading the size. Without the controls for role, company size and work setting the AWS gap rises to +13.6%: if a tool helps people into better-paid roles or companies, the main figure leaves that part out. And adding industry and management role lowers it to +8.9%.

**Confidence.** High that a gap exists among survey respondents for AWS, and for Spark in 2023-2024; medium for Snowflake. Medium for the size of all three.

Results: [survey_skill_gaps.csv](../results/survey_skill_gaps.csv), [robustness.csv](../results/robustness.csv), [matched_gap.csv](../results/matched_gap.csv)

## 2. US job ads point the same way, but weakly

<picture><source media="(prefers-color-scheme: dark)" srcset="img/survey_vs_ads_dark.png"><img src="img/survey_vs_ads.png" width="760" alt="Pay gaps in the survey and in US job ads for eight skills. AWS is +11% in the survey and +2% in ads."></picture>

*How to read this: the same skills in two separate sources. Violet is higher pay, gold is lower pay, grey is not clear.*

The ads are 13,903 US data-job ads from 2023 in which the employer states yearly pay. AWS, Spark, Snowflake and BigQuery go with higher pay in both sources, and R with lower pay in both. For AWS the ads show +2.3% (+0.2% to +4.5%), for Spark +3.3% (+1.3% to +5.2%) and for Snowflake +2.0% (+0.3% to +3.7%).

Is that agreement worth much? 9 of 22 skills have a clear gap in the survey and 11 in the ads. 5 of them are clear in the same direction. If the two lists were unrelated, about 2.5 would still match, and 5 or more would do so 5% of the time (100,000 random shuffles). That is borderline. Against five stricter checks AWS fails four, Snowflake three and Spark one:

| Check on the ads | AWS | Spark | Snowflake |
| --- | ---: | ---: | ---: |
| Main ads model | +2.3% (+0.2% to +4.5%) | +3.3% (+1.3% to +5.2%) | +2.0% (+0.3% to +3.7%) |
| Clear after correcting for 25 skills? | no | yes | no |
| One ad per company, title and pay | +1.5% (-0.3% to +3.5%) | +3.1% (+1.2% to +5.1%) | +1.9% (+0.2% to +3.7%) |
| Hourly jobs added | +1.8% (-0.2% to +3.8%) | +2.4% (+0.6% to +4.3%) | +2.9% (+0.6% to +5.3%) |
| Only companies with two or more ads (10,284) | +2.4% (-0.1% to +5.0%) | +3.2% (+1.0% to +5.4%) | +1.5% (-0.4% to +3.4%) |
| The same ads, compared within each company | +2.1% (+0.3% to +3.9%) | +1.1% (-0.8% to +2.9%) | +0.6% (-1.6% to +2.8%) |

The last two rows use the same ads: first compared with everybody, then only within their own company. Spark falls from +3.2% to +1.1%, which suggests that part of its ad gap is about which companies use it. AWS hardly moves.

Why are the ads so much lower? Country is not the reason: US respondents alone show +9.0% for AWS (+3.4% to +15.0%). Three explanations remain, and this data cannot separate them. An ad lists the tools of a whole team. Its pay is a range set for the job, while survey pay includes bonuses and shares. And people who use these tools may be stronger in ways the survey does not record. If the last one is true, the ad figure is closer to what the tool is worth.

The two sources disagree on one skill, Databricks: US respondents show +18.1% (+9.3% to +27.6%) and US ads -2.8% (-5.4% to -0.2%). It gets no clear answer. This comparison uses US respondents only, because the ads are from the US.

Python looks like a second case and is not. Its ad gap is +6.4% (+4.7% to +8.0%), and the survey shows -3.8% worldwide. Among US respondents, though, it is +0.5% (-6.7% to +8.2%), a range wide enough to include the ad figure. The survey can neither confirm nor reject it. Who is hiring matters here: among companies with two or more ads the gap is +5.5%, and within the same company +2.6% (+1.1% to +4.1%).

**Confidence.** Medium for the direction, low for the size: this is one country and one year.

Results: [source_comparison.csv](../results/source_comparison.csv), [ad_gap_variants.csv](../results/ad_gap_variants.csv)

## 3. SQL and Python lead demand, without a clear gap in the survey

<picture><source media="(prefers-color-scheme: dark)" srcset="img/demand_and_pay_dark.png"><img src="img/demand_and_pay.png" width="760" alt="Share of data-job ads and pay gap for nine skills. SQL is in 59% of ads and shows no clear pay gap."></picture>

*How to read this: the left side shows how often ads name a skill, the right side the pay gap among similar people.*

SQL is in 59% and Python in 58% of 525,102 data-job ads worldwide. Neither shows a clear gap in the survey: SQL -1.7% (-4.8% to +1.6%), Python -3.8% (-8.0% to +0.7%).

Job ads cover a wider range of work, and there both do. Python has the largest gap of all 25 skills in US ads, +6.4% (+4.7% to +8.0%), and SQL has +2.0%. Excel goes with -8.4% (-10.0% to -6.7%), most likely because it marks less technical jobs, although that could not be tested.

**Confidence.** High for demand in 2023. Low for the size of any Python or SQL gap, because only the ads show one.

Results: [demand_by_skill.csv](../results/demand_by_skill.csv), [decision_guide.csv](../results/decision_guide.csv)

## 4. The gap looks similar everywhere, but few countries can show it alone

<picture><source media="(prefers-color-scheme: dark)" srcset="img/aws_by_country_dark.png"><img src="img/aws_by_country.png" width="760" alt="The AWS gap in 12 countries, from +8% in Italy to +12% in Poland. Only the United States shows it firmly on its own data."></picture>

*How to read this: each bar borrows information from the other countries. "Alone?" says whether that country's own answers show the gap. "Weakly" means yes, until you correct for testing 12 countries.*

The model finds little difference between countries. AWS runs from +7.9% in Italy (+0.9% to +15.4%) to +12.3% in Poland (+4.5% to +20.6%), and the two ranges overlap almost completely. That is partly how the model works: small countries are pulled towards the average. On their own answers, three countries show a gap: the United States +9.0% (+3.4% to +15.0%), Germany +11.7% (+2.8% to +21.4%) and the United Kingdom +12.8% (+1.7% to +25.1%). India alone shows 0.0% (-20.5% to +25.7%), which rules nothing in or out.

Roles do not differ clearly either. The next table uses each role's own answers, and none of 15 comparisons between roles is clear after correction ([role_differences.csv](../results/role_differences.csv)):

| Skill | Analysts only | Scientists / ML only | Engineers only |
| --- | ---: | ---: | ---: |
| AWS | +6% (-4% to +17%), 224 of 866 | +11% (+6% to +16%), 1,033 of 2,217 | +12% (+7% to +18%), 1,093 of 2,018 |
| Apache Spark | 0% (-20% to +26%), 47 of 623 | +6% (-1% to +14%), 296 of 1,374 | +13% (+7% to +20%), 546 of 1,415 |
| Snowflake | +17% (+4% to +31%), 89 of 866 | +12% (+5% to +20%), 219 of 2,217 | +6% (+1% to +11%), 396 of 2,018 |
| BigQuery | +22% (+8% to +39%), 101 of 866 | +9% (+2% to +17%), 327 of 2,217 | +3% (-4% to +10%), 442 of 2,018 |
| Kubernetes | +8% (-9% to +29%), 44 of 866 | +12% (+6% to +18%), 477 of 2,217 | +6% (+1% to +12%), 568 of 2,018 |

What really separates the roles is demand. Only 6% of analyst ads name AWS, against 38% of engineer ads, and that is what the [advice per role](decision_guide.md#which-tool-for-which-role) is based on. The large analyst figures for Snowflake and BigQuery rest on 89 and 101 people.

<details><summary>AWS in each country, with demand and trend</summary>

| Country | AWS pay gap (95% interval) | AWS users | Clear on this country's data alone? | AWS in 2023 ads: analysts / engineers | Data jobs advertised, against a year ago |
| --- | ---: | ---: | ---: | ---: | ---: |
| United States | +10% (+6% to +14%) | 746 of 1,389 | yes | 6% / 46% | about the same (+4%) |
| United Kingdom | +12% (+6% to +19%) | 197 of 404 | weakly | 4% / 38% | slightly lower (-9%) |
| Germany | +9% (+3% to +15%) | 149 of 387 | weakly | 5% / 32% | lower (-17%) |
| France | +10% (+3% to +17%) | 95 of 250 | no | 5% / 31% | no index |
| India | +10% (+2% to +17%) | 116 of 225 | no | 9% / 40% | no index |
| Canada | +10% (+3% to +17%) | 80 of 175 | no | 6% / 37% | slightly lower (-6%) |
| Spain | +12% (+5% to +19%) | 79 of 152 | no | 8% / 39% | no index |
| Brazil | +11% (+3% to +19%) | 65 of 149 | no | 17% / 43% | no index |
| Australia | +8% (+1% to +16%) | 68 of 145 | no | 10% / 42% | lower (-18%) |
| Netherlands | +8% (+1% to +15%) | 53 of 135 | no | 4% / 24% | no index |
| Poland | +12% (+5% to +21%) | 50 of 117 | no | 7% / 37% | no index |
| Italy | +8% (+1% to +15%) | 43 of 103 | no | 4% / 33% | no index |

"No index" means that Indeed publishes no data-job index for that country. The last column compares the four weeks to 29 November 2026 with the same weeks a year earlier. Under 5% counts as "about the same", 5% to 10% as "slightly".

</details>

<details><summary>Spark, Snowflake, BigQuery and Kubernetes in each country</summary>

| Country | Spark | Snowflake | BigQuery | Kubernetes |
| --- | ---: | ---: | ---: | ---: |
| United States | +8% (+3% to +14%), 223 of 931 | +10% (+5% to +15%), 289 of 1,389 | +9% (+3% to +15%), 224 of 1,389 | +10% (+5% to +16%), 269 of 1,389 |
| United Kingdom | +9% (+1% to +17%), 62 of 268 | +10% (+3% to +18%), 49 of 404 | +6% (-1% to +14%), 62 of 404 | +9% (+2% to +16%), 71 of 404 |
| Germany | +10% (+2% to +18%), 65 of 267 | +12% (+5% to +21%), 33 of 387 | +10% (+3% to +19%), 54 of 387 | +8% (+2% to +15%), 90 of 387 |
| France | +8% (0% to +16%), 45 of 158 | not enough data (26 users) | +9% (+2% to +17%), 52 of 250 | +9% (+2% to +16%), 85 of 250 |
| India | +9% (0% to +18%), 51 of 138 | not enough data (27 users) | +9% (+1% to +18%), 46 of 225 | +10% (+2% to +18%), 49 of 225 |
| Canada | not enough data (24 users) | not enough data (28 users) | not enough data (25 users) | +9% (+2% to +17%), 32 of 175 |
| Spain | +11% (+3% to +20%), 38 of 106 | not enough data (12 users) | +6% (-2% to +14%), 30 of 152 | +10% (+2% to +18%), 36 of 152 |
| Brazil | not enough data (29 users) | not enough data (8 users) | +11% (+2% to +20%), 43 of 149 | not enough data (25 users) |
| Australia | not enough data (26 users) | not enough data (23 users) | not enough data (19 users) | not enough data (17 users) |
| Netherlands | +9% (+1% to +18%), 33 of 101 | not enough data (27 users) | not enough data (22 users) | +7% (0% to +15%), 39 of 135 |
| Poland | not enough data (19 users) | not enough data (17 users) | not enough data (27 users) | not enough data (28 users) |
| Italy | not enough data (13 users) | not enough data (12 users) | not enough data (14 users) | not enough data (19 users) |

</details>

<details><summary>Pay gaps in US ads for each role</summary>

| Skill | All data ads | Analyst | Scientist / ML | Engineer | Within the same company |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python | +6% (+5% to +8%) | +6% (+4% to +9%) | +7% (+3% to +10%) | +1% (-1% to +4%) | +3% (+1% to +4%) |
| SQL | +2% (0% to +4%) | +5% (+3% to +8%) | +1% (-1% to +4%) | -3% (-6% to 0%) | -1% (-3% to 0%) |
| AWS | +2% (0% to +5%) | +2% (-2% to +6%) | +4% (+1% to +7%) | +1% (-1% to +4%) | +2% (0% to +4%) |
| Apache Spark | +3% (+1% to +5%) | +7% (+1% to +13%) | +4% (+1% to +7%) | +2% (0% to +5%) | +1% (-1% to +3%) |
| Snowflake | +2% (0% to +4%) | +3% (0% to +7%) | 0% (-4% to +3%) | +3% (+1% to +5%) | +1% (-2% to +3%) |
| BigQuery | +4% (+1% to +7%) | +8% (+1% to +15%) | +10% (+3% to +18%) | 0% (-4% to +3%) | +1% (-2% to +4%) |
| Tableau | +1% (-1% to +2%) | +4% (+2% to +6%) | 0% (-2% to +3%) | -5% (-7% to -3%) | 0% (-2% to +2%) |
| Power BI | -2% (-3% to 0%) | 0% (-2% to +2%) | -5% (-9% to -2%) | -1% (-4% to +2%) | 0% (-2% to +2%) |
| Excel | -8% (-10% to -7%) | -8% (-10% to -7%) | -5% (-8% to -1%) | -5% (-10% to 0%) | -4% (-6% to -2%) |
| R | -3% (-5% to -2%) | -2% (-4% to +1%) | -4% (-6% to -2%) | -6% (-9% to -2%) | -1% (-2% to +1%) |
| *Ads* | 13,903 | 4,707 | 5,168 | 4,028 | 10,284 |

</details>

A separate model on 96,561 people in all technical roles finds an AWS gap of +10.1% outside data work too, so the pattern is not special to data jobs.

**Confidence.** Medium for countries, because the figures assume that countries resemble each other. High that engineers and scientists each show the AWS gap; low for any difference between roles.

Results: [skill_gaps_by_group.csv](../results/skill_gaps_by_group.csv), [skill_gaps_single_country.csv](../results/skill_gaps_single_country.csv), [skill_gaps_single_role.csv](../results/skill_gaps_single_role.csv)

## 5. Demand is lower than a year ago outside the US

<picture><source media="(prefers-color-scheme: dark)" srcset="img/demand_trend_dark.png"><img src="img/demand_trend.png" width="760" alt="Weekly index of data and analytics job ads since 2023 for five countries. Change in a year: Germany -17%, Australia -18%, United States +4%."></picture>

*How to read this: 100 is the level of February 2020. The line shows change over time, not how many jobs there are, so heights cannot be compared between countries.*

Over a year the index for data and analytics jobs moved by -17.0% in Germany, -17.6% in Australia, -9.3% in the United Kingdom, -5.6% in Canada and +4.3% in the United States. These compare four-week averages. The last week alone would say -23% for Germany and a 13-week average -14%.

The 12-week forecast is "no change" in all five countries. For Germany that means about 66.3 in mid-February 2027, with a likely range of 60.8 to 72.2.

That is not for lack of trying. Three models competed with "no change". On forecasts that ended before 2025, a simple trend had the lowest error of the three in every country, far below "no change" in four of them. On forecasts from 2025 on, it lost everywhere. Its error was higher in all five countries. How sure that is, I cannot say: the later period holds 43 overlapping forecasts per country, which amounts to only a few independent ones.

| Country | Best model before 2025 | Its error against "no change", before 2025 | The same from 2025 on | Error of "no change", index points | 80% range held | 95% range held |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| United States | recent trend | -48% | +19% | 4.4 | 90% | 97% |
| United Kingdom | recent trend | -40% | +20% | 4.4 | 92% | 98% |
| Germany | recent trend | -35% | +12% | 3.7 | 88% | 97% |
| Canada | recent trend | -28% | +37% | 6.7 | 90% | 98% |
| Australia | recent trend | +1% | +27% | 7.4 | 79% | 93% |

The trend model did well while the market fell steadily in 2022 and 2023, and it kept drawing that line after the fall had slowed.

**Confidence.** High that Germany is lower, medium for Australia (a jumpy, often revised series) and the United Kingdom, low for Canada. The index covers the whole occupation, so it says nothing about single skills.

Results: [demand_trend.csv](../results/demand_trend.csv), [forecast_backtest.csv](../results/forecast_backtest.csv)
