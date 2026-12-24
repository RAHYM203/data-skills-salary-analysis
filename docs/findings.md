# Findings

"Gap" always means an average difference between groups of people or ads, not an effect of learning a skill. Pay is in June 2026 US dollars, and ranges in brackets are 95% intervals.

Each section ends with a confidence level. High means clear in the main analysis and in all robustness checks with enough data. Medium means clear in the main analysis, but leaning on an assumption or on one source. Low means suggestive only.

## 1. AWS, Spark and Snowflake go with about 10% higher pay, far less than the raw gap

| Skill | Raw gap | Adjusted gap | 95% interval | Users | Sample |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS | +30.4% | +10.8% | +7.5% to +14.3% | 2,350 | 5,101 |
| Apache Spark (2023-2024 only) | +16.4% | +10.3% | +5.9% to +14.9% | 889 | 3,412 |
| Snowflake | +44.9% | +10.0% | +5.9% to +14.2% | 704 | 5,101 |

All three stay clear after correcting for testing 22 skills, but they cannot be ranked. The difference between AWS and Snowflake, for example, is +0.7% (-4.4% to +6.2%).

A raw gap mixes the skill with who uses it. For Snowflake most of the raw gap is country: the tool is common in the United States, where pay is highest. For AWS, country, experience, role and job details all matter. Spark goes the other way. Its users more often live in lower-paying countries, which hides part of the gap in the raw figure. The step-by-step table is in [method.md](method.md#adjusted-gap).

Confidence that a gap exists among survey respondents is high for AWS, high for Spark in 2023-2024 and medium for Snowflake. For the size of all three it is medium. AWS is clear in every check below, including each survey year alone. Snowflake is clear except in 2025 alone and 2026 alone. Spark is clear in both years it was asked, but cannot be checked after 2024.

Code: [models.py, survey_gaps](../src/skillpay/models.py) · Results: [survey_skill_gaps.csv](../results/survey_skill_gaps.csv), [gap_ladder.csv](../results/gap_ladder.csv)

![Raw and adjusted gaps](img/raw_vs_adjusted.png)

## 2. US job ads agree on the direction, but their gaps are two to five times smaller

Four skills go with higher pay in both sources (same direction, both intervals exclude zero): AWS +2.3% (+0.2% to +4.5%), Spark +3.3% (+1.3% to +5.2%), Snowflake +2.0% (+0.3% to +3.7%) and BigQuery +4.0% (+0.7% to +7.3%). R goes with lower pay in both: -7.3% in the survey (-10.4% to -4.1%) and -3.4% in ads (-5.1% to -1.7%). The ads sample is 13,903 US ads with an employer's yearly pay, 2023.

How much does this agreement prove? Of the 22 skills, 9 have a clear gap in the survey and 11 in the ads. If the two lists had nothing to do with each other, about 2.5 skills would still agree by chance; 5 did. That is some support, not proof. Taken alone, the ad results for AWS, Snowflake and BigQuery are fragile. They do not survive the correction for testing 25 skills, and adding hourly jobs lowers AWS to +1.8% (-0.2% to +3.8%). Spark passes both tests. When only ads of the same company are compared, AWS stays clear (+2.1%, +0.3% to +3.9%) but Spark (+1.1%), Snowflake and BigQuery do not. So part of the ad gap is about which companies use these tools.

Country is not the reason why ads show less: among US respondents alone, the survey gap for AWS is +9.0% (+3.4% to +15.0%, n = 1,389). There are other possible reasons, none of which could be tested here. An ad lists the skills of the whole team. Its pay is a range set for the job, while survey pay includes bonuses and shares. And people who use these tools may be stronger in ways the survey does not record; if so, the ad figure is the more cautious guide.

The sources disagree on Databricks (+8.2% in the survey, -2.8% in ads) and differ on Python: -3.8% in the survey (-8.0% to +0.7%), +6.4% in ads (+4.7% to +8.0%). In the survey 4,444 of 5,101 people use Python, so there are few non-users to compare with. In ads, Python may mark more technical jobs.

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

The analyst column looks different from the rest: Python, SQL and Tableau go with higher pay, while AWS is unclear.

Confidence is medium for the direction and low for the size, because this is one country and one year of ads.

Code: [models.py, ad_gaps and compare_sources](../src/skillpay/models.py) · Results: [source_comparison.csv](../results/source_comparison.csv)

![Survey against job ads](img/survey_vs_ads.png)

## 3. The most requested skills show no clear pay gap in the survey, but Python does in US ads

SQL appears in 59% of 525,102 data-job ads that list skills. Its adjusted gap is -1.7% (-4.8% to +1.6%, n = 5,101). Azure appears in 20% of ads with a gap of -1.3% (-4.3% to +1.8%). In US ads, Python goes with +6.4% (+4.7% to +8.0%) and SQL with +2.0% (+0.3% to +3.7%). Excel, which only the ads cover, goes with -8.4% (-10.0% to -6.7%, n = 13,903).

SQL and Python are common requirements. Most survey respondents know both, so the two do not separate people on pay. Job offers include less technical jobs, and there they do to some degree. Excel's lower figure may also mark less technical jobs, which could not be tested; it does not mean that knowing Excel lowers pay.

Confidence is high for Azure, low for the size of any Python or SQL gap (the sources differ) and low for Excel, Power BI and Tableau (one source).

Code: [sql/10_aggregates.sql](../sql/10_aggregates.sql) · Results: [demand_by_skill.csv](../results/demand_by_skill.csv)

![Pay gap against demand](img/pay_vs_demand.png)

## 4. The gap looks similar across countries, but few can show it alone

When information is shared between countries, the AWS gap runs from +8.7% (+0.8% to +17.2%, n = 145) in Australia to +13.5% (+5.1% to +22.6%, n = 117) in Poland, and every interval is above zero.

With each country's data alone, only three intervals are above zero: United States +9.0% (+3.4% to +15.0%), United Kingdom +12.8% (+1.7% to +25.1%) and Germany +11.7% (+2.8% to +21.4%). After correcting for testing 12 countries, only the United States stays clear (corrected p = 0.018; Germany 0.10, United Kingdom 0.23). India alone shows 0.0% (-20.5% to +25.7%), which neither supports nor rules out a gap.

The table for all 12 countries is in the [README](../README.md#by-country). Other skills with a clear overall gap, with users and sample in each country (Spark: 2023-2024 only):

| Country | Spark | Snowflake | BigQuery | Kubernetes |
| --- | ---: | ---: | ---: | ---: |
| United States | +9% (+3% to +15%), 223 of 931 | +10% (+4% to +16%), 289 of 1,389 | +9% (+2% to +15%), 224 of 1,389 | +10% (+4% to +16%), 269 of 1,389 |
| United Kingdom | +10% (+1% to +18%), 62 of 268 | +11% (+3% to +20%), 49 of 404 | +6% (-2% to +15%), 62 of 404 | +8% (0% to +16%), 71 of 404 |
| Germany | +11% (+2% to +19%), 65 of 267 | +12% (+4% to +22%), 33 of 387 | +10% (+2% to +19%), 54 of 387 | +7% (0% to +15%), 90 of 387 |
| France | +8% (0% to +18%), 45 of 158 | not enough data (26 users) | +9% (+1% to +18%), 52 of 250 | +8% (0% to +16%), 85 of 250 |
| India | +9% (+1% to +19%), 51 of 138 | not enough data (27 users) | +10% (+1% to +19%), 46 of 225 | +11% (+3% to +20%), 49 of 225 |
| Canada | not enough data (24 users) | not enough data (28 users) | not enough data (25 users) | +8% (0% to +17%), 32 of 175 |
| Spain | +11% (+2% to +21%), 38 of 106 | not enough data (12 users) | +6% (-2% to +15%), 30 of 152 | +9% (0% to +18%), 36 of 152 |
| Brazil | not enough data (29 users) | not enough data (8 users) | +12% (+3% to +22%), 43 of 149 | not enough data (25 users) |
| Australia | not enough data (26 users) | not enough data (23 users) | not enough data (19 users) | not enough data (17 users) |
| Netherlands | +10% (+1% to +20%), 33 of 101 | not enough data (27 users) | not enough data (22 users) | +7% (-1% to +15%), 39 of 135 |
| Poland | not enough data (19 users) | not enough data (17 users) | not enough data (27 users) | not enough data (28 users) |
| Italy | not enough data (13 users) | not enough data (12 users) | not enough data (14 users) | not enough data (19 users) |

The next table uses each role's survey answers alone, with users and sample in each cell. For analysts the AWS and Spark gaps are not clear on their own data, so the dashboard's analyst figures for them lean on scientists and engineers. Snowflake (+17%, +3.8% to +31.1%) and BigQuery (+22%, +7.8% to +38.6%) are clear for analysts, but rest on 89 and 101 users, and only BigQuery passes the correction for testing many skills (corrected p = 0.038).

| Skill | Analysts only | Scientists / ML only | Engineers only |
| --- | ---: | ---: | ---: |
| AWS | +6% (-4% to +17%), 224 of 866 | +11% (+6% to +16%), 1,033 of 2,217 | +12% (+7% to +18%), 1,093 of 2,018 |
| Apache Spark | 0% (-20% to +26%), 47 of 623 | +6% (-1% to +14%), 296 of 1,374 | +13% (+7% to +20%), 546 of 1,415 |
| Snowflake | +17% (+4% to +31%), 89 of 866 | +12% (+5% to +20%), 219 of 2,217 | +6% (+1% to +11%), 396 of 2,018 |
| BigQuery | +22% (+8% to +39%), 101 of 866 | +9% (+2% to +17%), 327 of 2,217 | +3% (-4% to +10%), 442 of 2,018 |
| Kubernetes | +8% (-9% to +29%), 44 of 866 | +12% (+6% to +18%), 477 of 2,217 | +6% (+1% to +12%), 568 of 2,018 |

The pooled figures use data roles only. A second model on 96,561 professionals in all roles gives an AWS gap of +10.1% for other roles and finds no reliable difference for data roles (+0.3%, -2.7% to +3.4%).

Confidence is medium, because the country figures assume that countries resemble each other.

Code: [stats.py, PooledSlopes](../src/skillpay/stats.py) · Results: [skill_gaps_by_group.csv](../results/skill_gaps_by_group.csv), [skill_gaps_single_country.csv](../results/skill_gaps_single_country.csv)

![AWS gap by country](img/aws_by_country.png)

## 5. Advertised demand is lower than a year ago in Germany and Australia, slightly lower in the United Kingdom and Canada

The "Data & Analytics" index, averaged over the four weeks to 29 November 2026 and compared with the same weeks a year earlier, changed by -17.0% in Germany, -9.3% in the United Kingdom, -17.6% in Australia, -5.6% in Canada (slightly lower) and +4.3% in the United States (about the same). The size depends on the period. With 13-week averages Germany is -14% and the United Kingdom -5%; with the last week alone they are -23% and -14%, because the index fell quickly in November.

For the week of 15 February 2027 the forecast is 64.5 for Germany (95% range 59.2 to 70.3; now 66.3) and 63.4 for the United States (59.1 to 68.0; now 63.4).

Only in Germany did a model clearly beat "no change", both since 2022 (-24% error) and in the last 52 weeks (-10%). In the United States a model was better during the large fall of 2022-2023 but not in the last 52 weeks, so "no change" is published there and in the other three countries. The model was chosen and scored on the same past dates (122 forecast dates per country since 2022), so its advantage may be slightly overstated.

Confidence is high that Germany is lower, medium for the United Kingdom and for Australia (a volatile series with large revisions), and low for Canada. It is medium for the German forecast and low for the others. The index covers the occupation, not single skills, and past values are revised.

Code: [forecast.py](../src/skillpay/forecast.py) · Results: [demand_trend.csv](../results/demand_trend.csv), [forecast_backtest.csv](../results/forecast_backtest.csv)

![Demand index and forecast](img/demand_forecast.png)

## Robustness checks

| Check | n | AWS | Spark | Snowflake | BigQuery | Kubernetes | R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main result | 5,101 | +11% (+7% to +14%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +9% (+4% to +14%) | +9% (+5% to +13%) | -7% (-10% to -4%) |
| Outliers: only 1,000 to 1,000,000 USD | 5,202 | +10% (+6% to +14%) | +12% (+6% to +18%) | +10% (+5% to +16%) | +7% (0% to +14%) | +12% (+7% to +17%) | -7% (-11% to -3%) |
| Outliers: pay within a factor of 4 of the country median | 4,948 | +10% (+7% to +13%) | +9% (+5% to +13%) | +8% (+4% to +11%) | +8% (+4% to +12%) | +9% (+6% to +12%) | -6% (-9% to -4%) |
| Outliers: extreme 1% capped instead of removed | 5,202 | +10% (+6% to +14%) | +12% (+6% to +17%) | +10% (+5% to +15%) | +8% (+2% to +15%) | +11% (+7% to +16%) | -7% (-10% to -3%) |
| Latest year only (2026) | 527 | +14% (+2% to +28%) | not asked | +12% (-2% to +28%) | -2% (-17% to +18%) | +5% (-9% to +21%) | -13% (-26% to +2%) |
| 2023 only | 2,259 | +8% (+3% to +13%) | +8% (+3% to +13%) | +11% (+5% to +18%) | +11% (+4% to +19%) | +6% (0% to +12%) | -2% (-7% to +2%) |
| 2024 only | 1,153 | +14% (+6% to +22%) | +15% (+6% to +23%) | +9% (+1% to +18%) | +1% (-9% to +12%) | +13% (+5% to +22%) | -9% (-15% to -2%) |
| 2025 only | 1,162 | +13% (+5% to +21%) | not asked | +9% (-1% to +20%) | +18% (+6% to +30%) | +8% (+1% to +16%) | -14% (-21% to -7%) |
| Latest two years (2025-2026) | 1,689 | +13% (+7% to +20%) | not asked | +8% (+1% to +16%) | +11% (+2% to +21%) | +8% (+1% to +15%) | -13% (-19% to -7%) |
| United States excluded | 3,712 | +12% (+8% to +16%) | +11% (+5% to +17%) | +10% (+5% to +16%) | +9% (+3% to +15%) | +7% (+2% to +12%) | -5% (-9% to -1%) |
| Full-time employees only | 4,074 | +8% (+5% to +12%) | +9% (+5% to +14%) | +10% (+5% to +14%) | +4% (-1% to +9%) | +8% (+4% to +12%) | -6% (-9% to -3%) |
| Without the control for number of other tools | 5,101 | +11% (+8% to +15%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +8% (+3% to +13%) | +9% (+6% to +13%) | -7% (-10% to -4%) |
| Without controls for role; company size and work setting | 5,101 | +14% (+10% to +17%) | +14% (+9% to +19%) | +12% (+8% to +16%) | +12% (+7% to +17%) | +11% (+7% to +15%) | -8% (-11% to -5%) |
| Without AI/ML engineers (2025-2026) | 4,664 | +11% (+7% to +14%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +9% (+4% to +14%) | +9% (+5% to +13%) | -5% (-8% to -2%) |
| Without people listing more than 60 tools | 5,093 | +11% (+7% to +14%) | +10% (+6% to +15%) | +10% (+6% to +14%) | +9% (+4% to +14%) | +8% (+5% to +12%) | -7% (-10% to -4%) |
| Only people who stated industry and manager role | 3,584 | +9% (+6% to +13%) | +11% (+5% to +17%) | +8% (+4% to +14%) | +9% (+4% to +15%) | +8% (+4% to +13%) | -9% (-12% to -5%) |
| Same people, with industry and manager controls | 3,584 | +9% (+5% to +13%) | +10% (+4% to +16%) | +7% (+2% to +12%) | +8% (+3% to +14%) | +7% (+3% to +12%) | -7% (-11% to -3%) |

AWS stays clear in every check, and Spark in every check that can be made. Snowflake is unclear in 2025 alone and 2026 alone, but clear in the two years together. BigQuery is weaker: unclear among full-time employees, in 2024 alone and in 2026 alone. Kubernetes is unclear in 2026 alone; R in 2023 alone and 2026 alone. Industry and management role explain little of any gap.

Leaving out role, company size and work setting raises the AWS gap to +13.6%. If a skill helps people move into better-paid roles or companies, the main figure leaves that part out.
