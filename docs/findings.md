# Findings

Five findings, each with one chart. "Gap" always means an average difference between groups of people or ads. It is not the effect of learning a skill. Pay is in June 2026 US dollars and brackets hold 95% intervals, the likely range.

1. [The raw gaps shrink to about 10%](#1-the-raw-gaps-shrink-to-about-10)
2. [US job ads point the same way, but weakly](#2-us-job-ads-point-the-same-way-but-weakly)
3. [SQL and Python lead demand, and the sources disagree about their pay](#3-sql-and-python-lead-demand-and-the-sources-disagree-about-their-pay)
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

What sits behind the raw gap differs by skill. For Snowflake it is mostly country: the tool is common in the United States, where pay is highest. For AWS, experience and role matter most. Spark is the other way round, because many of its users live in lower-paid countries, which hides part of the gap. [Method](method.md#from-raw-to-adjusted) shows the steps.

All three gaps survive the correction for testing 22 skills. None is clearly larger than another: AWS minus Snowflake is +0.7% (-4.4% to +6.2%).

### Does it depend on how it is measured?

<picture><source media="(prefers-color-scheme: dark)" srcset="img/robustness_dark.png"><img src="img/robustness.png" width="760" alt="The gaps for AWS, Spark and Snowflake under ten checks. AWS stays clear in all of them, Snowflake is not clear in 2025 or 2026 alone."></picture>

*How to read this: each row repeats the calculation in another way. A bar whose thin line stays right of "same pay" is still clear.*

The size moves, the direction does not. Matched groups give the largest figures because they do not take the other skills into account. The median gives Snowflake its lowest, +7.1% (+3.5% to +10.8%), so a few very high salaries push its average up.

Snowflake does fail in two smaller samples: 2025 alone (-0.6% to +20.4%) and 2026 alone (-2.4% to +28.2%). AWS is clear in each of the four years.

<details><summary>All checks for six skills</summary>

| Check | n | AWS | Spark | Snowflake | BigQuery | Kubernetes | R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main result | 5,101 | +11% (+7% to +14%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +9% (+4% to +14%) | +9% (+5% to +13%) | -7% (-10% to -4%) |
| Median instead of average | 5,101 | +10% (+8% to +13%) | +9% (+6% to +13%) | +7% (+3% to +11%) | +8% (+4% to +12%) | +8% (+4% to +11%) | -7% (-9% to -4%) |
| Weighted by how likely people are to state pay | 5,101 | +12% (+8% to +16%) | +11% (+5% to +16%) | +9% (+4% to +15%) | +10% (+4% to +16%) | +9% (+5% to +13%) | -8% (-12% to -4%) |
| Outliers: only 1,000 to 1,000,000 USD | 5,202 | +10% (+6% to +14%) | +12% (+6% to +18%) | +10% (+5% to +16%) | +7% (0% to +14%) | +12% (+7% to +17%) | -7% (-11% to -3%) |
| Outliers: pay within a factor of 4 of the country median | 4,948 | +10% (+7% to +13%) | +9% (+5% to +13%) | +8% (+4% to +11%) | +8% (+4% to +12%) | +9% (+6% to +12%) | -6% (-9% to -4%) |
| Outliers: extreme 1% capped instead of removed | 5,202 | +10% (+6% to +14%) | +12% (+6% to +17%) | +10% (+5% to +15%) | +8% (+2% to +15%) | +11% (+7% to +16%) | -7% (-10% to -3%) |
| 2023 only | 2,259 | +8% (+3% to +13%) | +8% (+3% to +13%) | +11% (+5% to +18%) | +11% (+4% to +19%) | +6% (0% to +12%) | -2% (-7% to +2%) |
| 2024 only | 1,153 | +14% (+6% to +22%) | +15% (+6% to +23%) | +9% (+1% to +18%) | +1% (-9% to +12%) | +13% (+5% to +22%) | -9% (-15% to -2%) |
| 2025 only | 1,162 | +13% (+5% to +21%) | not asked | +9% (-1% to +20%) | +18% (+6% to +30%) | +8% (+1% to +16%) | -14% (-21% to -7%) |
| 2026 only | 527 | +14% (+2% to +28%) | not asked | +12% (-2% to +28%) | -2% (-17% to +18%) | +5% (-9% to +21%) | -13% (-26% to +2%) |
| 2025 and 2026 | 1,689 | +13% (+7% to +20%) | not asked | +8% (+1% to +16%) | +11% (+2% to +21%) | +8% (+1% to +15%) | -13% (-19% to -7%) |
| 2023 and 2024 | 3,412 | +10% (+6% to +14%) | +10% (+6% to +15%) | +11% (+6% to +16%) | +8% (+3% to +15%) | +9% (+4% to +14%) | -5% (-8% to -1%) |
| 2023 and 2024, also adjusted for Spark and libraries | 3,412 | +9% (+5% to +13%) | +10% (+6% to +15%) | +11% (+6% to +16%) | +8% (+2% to +14%) | +8% (+3% to +13%) | -5% (-9% to -1%) |
| United States excluded | 3,712 | +12% (+8% to +16%) | +11% (+5% to +17%) | +10% (+5% to +16%) | +9% (+3% to +15%) | +7% (+2% to +12%) | -5% (-9% to -1%) |
| Full-time employees only | 4,074 | +8% (+5% to +12%) | +9% (+5% to +14%) | +10% (+5% to +14%) | +4% (-1% to +9%) | +8% (+4% to +12%) | -6% (-9% to -3%) |
| Without AI/ML engineers (2025-2026) | 4,664 | +11% (+7% to +14%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +9% (+4% to +14%) | +9% (+5% to +13%) | -5% (-8% to -2%) |
| Without people listing more than 60 tools | 5,093 | +11% (+7% to +14%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +9% (+4% to +14%) | +8% (+5% to +12%) | -7% (-10% to -4%) |
| Without the control for number of other tools | 5,101 | +11% (+8% to +15%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +8% (+3% to +13%) | +9% (+6% to +13%) | -7% (-10% to -4%) |
| Without controls for role; company size and work setting | 5,101 | +14% (+10% to +17%) | +14% (+9% to +19%) | +12% (+8% to +16%) | +12% (+7% to +17%) | +11% (+7% to +15%) | -8% (-11% to -5%) |
| Only people who stated industry and manager role | 3,584 | +9% (+6% to +13%) | +11% (+5% to +17%) | +8% (+4% to +14%) | +9% (+4% to +15%) | +8% (+4% to +13%) | -9% (-12% to -5%) |
| Same people, with industry and manager controls | 3,584 | +9% (+5% to +13%) | +10% (+4% to +16%) | +7% (+2% to +12%) | +8% (+3% to +14%) | +7% (+3% to +12%) | -7% (-11% to -3%) |

BigQuery is unclear among full-time employees, in 2024 alone and in 2026 alone. Kubernetes is unclear in 2026 alone, R in 2023 and 2026 alone. Without role, company size and work setting the AWS gap rises to +13.6%. If a tool helps people into better-paid roles or companies, the main figure leaves that part out.

</details>

**Confidence.** High that a gap exists among survey respondents for AWS, and for Spark in 2023-2024; medium for Snowflake. Medium for the size of all three.

Results: [survey_skill_gaps.csv](../results/survey_skill_gaps.csv), [robustness.csv](../results/robustness.csv), [matched_gap.csv](../results/matched_gap.csv)

## 2. US job ads point the same way, but weakly

<picture><source media="(prefers-color-scheme: dark)" srcset="img/survey_vs_ads_dark.png"><img src="img/survey_vs_ads.png" width="760" alt="Pay gaps in the survey and in US job ads for eight skills. AWS is +11% in the survey and +2% in ads."></picture>

*How to read this: the same skills in two separate sources. Violet is higher pay, gold is lower pay, grey is not clear.*

The ads are 13,903 US data-job ads from 2023 in which the employer states yearly pay. AWS, Spark, Snowflake and BigQuery go with higher pay in both sources, and R with lower pay in both. For AWS the ads show +2.3% (+0.2% to +4.5%), for Spark +3.3% (+1.3% to +5.2%) and for Snowflake +2.0% (+0.3% to +3.7%).

Is that agreement worth much? 9 of 22 skills have a clear gap in the survey and 11 in the ads. 5 of them are clear in the same direction. If the two lists were unrelated, about 2.5 would still match, and 5 or more would do so 5% of the time (100,000 random shuffles). That is borderline. And each of the three tools fails at least one stricter check:

| Check on the ads | AWS | Spark | Snowflake |
| --- | ---: | ---: | ---: |
| Main ads model | +2.3% (+0.2% to +4.5%) | +3.3% (+1.3% to +5.2%) | +2.0% (+0.3% to +3.7%) |
| Clear after correcting for 25 skills? | no | yes | no |
| One ad per company, title and pay | +1.5% (-0.3% to +3.5%) | +3.1% (+1.2% to +5.1%) | +1.9% (+0.2% to +3.7%) |
| Hourly jobs added | +1.8% (-0.2% to +3.8%) | +2.4% (+0.6% to +4.3%) | +2.9% (+0.6% to +5.3%) |
| Ads of the same company compared | +2.1% (+0.3% to +3.9%) | +1.1% (-0.8% to +2.9%) | +0.6% (-1.6% to +2.8%) |

The last row suggests that part of the ad gap for Spark and Snowflake is about which companies use them.

Why are the ads so much lower? Country is not the reason: US respondents alone show +9.0% for AWS (+3.4% to +15.0%). Three explanations remain, and this data cannot separate them. An ad lists the tools of a whole team. Its pay is a range set for the job, while survey pay includes bonuses and shares. And people who use these tools may be stronger in ways the survey does not record. If the last one is true, the ad figure is the better guide.

The two sources disagree on Databricks, so it is classed as "not enough evidence". They also differ on Python: -3.8% in the survey (-8.0% to +0.7%) and +6.4% in the ads (+4.7% to +8.0%). 4,444 of 5,101 survey respondents use Python, which leaves few people to compare with.

**Confidence.** Medium for the direction, low for the size: this is one country and one year.

Results: [source_comparison.csv](../results/source_comparison.csv), [ad_gap_variants.csv](../results/ad_gap_variants.csv)

## 3. SQL and Python lead demand, and the sources disagree about their pay

<picture><source media="(prefers-color-scheme: dark)" srcset="img/demand_and_pay_dark.png"><img src="img/demand_and_pay.png" width="760" alt="Share of data-job ads and pay gap for nine skills. SQL is in 59% of ads and shows no clear pay gap."></picture>

*How to read this: the left side shows how often ads name a skill, the right side the pay gap among similar people.*

SQL is in 59% and Python in 58% of 525,102 data-job ads worldwide. Neither shows a clear gap in the survey: SQL -1.7% (-4.8% to +1.6%), Python -3.8% (-8.0% to +0.7%). Most people in the survey already use them, which leaves a small and unusual group to compare with.

Job ads cover a wider range of work, and there both do. Python has the largest gap of all 25 skills in US ads, +6.4% (+4.7% to +8.0%), and SQL has +2.0%. Excel goes with -8.4% (-10.0% to -6.7%), most likely because it marks less technical jobs, although that could not be tested.

**Confidence.** High for demand in 2023. Low for the size of any Python or SQL gap, because the sources differ.

Results: [demand_by_skill.csv](../results/demand_by_skill.csv), [decision_guide.csv](../results/decision_guide.csv)

## 4. The gap looks similar everywhere, but few countries can show it alone

<picture><source media="(prefers-color-scheme: dark)" srcset="img/aws_by_country_dark.png"><img src="img/aws_by_country.png" width="760" alt="The AWS gap in 12 countries, from +8% in Italy to +12% in Poland. Only the United States shows it firmly on its own data."></picture>

*How to read this: each bar borrows information from the other countries. "Alone?" says whether that country's own answers show the gap. "Weakly" means yes, until you correct for testing 12 countries.*

The model finds little difference between countries. AWS runs from +7.9% in Italy (+0.9% to +15.4%) to +12.3% in Poland (+4.5% to +20.6%), and the two ranges overlap almost completely. That is partly how the model works: small countries are pulled towards the average. On their own answers, three countries show a gap: the United States +9.0% (+3.4% to +15.0%), Germany +11.7% (+2.8% to +21.4%) and the United Kingdom +12.8% (+1.7% to +25.1%). India alone shows 0.0% (-20.5% to +25.7%), which rules nothing in or out.

The next table uses each role's own answers. The estimates vary more here, though most ranges still overlap:

| Tool | Data engineer | Data scientist / ML | Data analyst |
| --- | --- | --- | --- |
| AWS | **Yes.** +12% (+7% to +18%), 38% of ads | **Yes.** +11% (+6% to +16%), 20% of ads | No. +6% (-4% to +17%), 6% of ads<br>gap not clear |
| Apache Spark | **Yes.** +13% (+7% to +20%), 38% of ads | No. +6% (-1% to +14%), 21% of ads<br>gap not clear | No. 0% (-20% to +26%), 4% of ads<br>gap not clear |
| Snowflake | No. +6% (+1% to +11%), 17% of ads<br>not clear after correction | No. +12% (+5% to +20%), 4% of ads<br>too few ads | No. +17% (+4% to +31%), 4% of ads<br>not clear after correction |
| Kubernetes | No. +6% (+1% to +12%), 9% of ads<br>not clear after correction | No. +12% (+6% to +18%), 4% of ads<br>too few ads | No. +8% (-9% to +29%), 1% of ads<br>gap not clear |
| BigQuery | No. +3% (-4% to +10%), 6% of ads<br>gap not clear | No. +9% (+2% to +17%), 2% of ads<br>not clear after correction | No. +22% (+8% to +39%), 2% of ads<br>too few ads |

What really separates the roles is demand. Only 6% of analyst ads name AWS, against 38% of engineer ads, and analysts alone show no clear gap for AWS or Spark. For analysts Snowflake and BigQuery look large, but those figures rest on 89 and 101 people, and only BigQuery survives the correction for many skills.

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

**Confidence.** Medium for countries, because the figures assume that countries resemble each other. High that engineers show the AWS and Spark gaps and scientists the AWS gap; low for analysts.

Results: [skill_gaps_by_group.csv](../results/skill_gaps_by_group.csv), [skill_gaps_single_country.csv](../results/skill_gaps_single_country.csv), [skill_gaps_single_role.csv](../results/skill_gaps_single_role.csv)

## 5. Demand is lower than a year ago outside the US

<picture><source media="(prefers-color-scheme: dark)" srcset="img/demand_trend_dark.png"><img src="img/demand_trend.png" width="760" alt="Weekly index of data and analytics job ads since 2023 for five countries. Change in a year: Germany -17%, Australia -18%, United States +4%."></picture>

*How to read this: 100 is the level of February 2020. The line shows change over time, not how many jobs there are, so heights cannot be compared between countries.*

Over a year the index for data and analytics jobs moved by -17.0% in Germany, -17.6% in Australia, -9.3% in the United Kingdom, -5.6% in Canada and +4.3% in the United States. These compare four-week averages. The last week alone would say -23% for Germany and a 13-week average -14%.

The 12-week forecast is "no change" in all five countries. For Germany that means about 66.3 in mid-February 2027, with a likely range of 60.8 to 72.2.

That is not for lack of trying. Three models competed with "no change". On forecasts that ended before 2025, a simple trend had the lowest error of the three in every country, far below "no change" in four of them. Tested on forecasts from 2025 on, it was worse everywhere:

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
