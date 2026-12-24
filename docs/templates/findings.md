# Findings

"Gap" always means an average difference between groups of people or ads, not an effect of learning a skill. Pay is in June 2026 US dollars, and ranges in brackets are 95% intervals.

Each section ends with a confidence level. High means clear in the main analysis and in all robustness checks with enough data. Medium means clear in the main analysis, but leaning on an assumption or on one source. Low means suggestive only.

## 1. AWS, Spark and Snowflake go with about 10% higher pay, far less than the raw gap

| Skill | Raw gap | Adjusted gap | 95% interval | Users | Sample |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS | {{survey_skill_gaps | skill_id=aws | raw_gap | pct1}} | {{survey_skill_gaps | skill_id=aws | gap | pct1}} | {{survey_skill_gaps | skill_id=aws | ci}} | {{survey_skill_gaps | skill_id=aws | users | int}} | {{survey_skill_gaps | skill_id=aws | n | int}} |
| Apache Spark (2023-2024 only) | {{survey_skill_gaps | skill_id=spark | raw_gap | pct1}} | {{survey_skill_gaps | skill_id=spark | gap | pct1}} | {{survey_skill_gaps | skill_id=spark | ci}} | {{survey_skill_gaps | skill_id=spark | users | int}} | {{survey_skill_gaps | skill_id=spark | n | int}} |
| Snowflake | {{survey_skill_gaps | skill_id=snowflake | raw_gap | pct1}} | {{survey_skill_gaps | skill_id=snowflake | gap | pct1}} | {{survey_skill_gaps | skill_id=snowflake | ci}} | {{survey_skill_gaps | skill_id=snowflake | users | int}} | {{survey_skill_gaps | skill_id=snowflake | n | int}} |

All three stay clear after correcting for testing 22 skills, but they cannot be ranked. The difference between AWS and Snowflake, for example, is {{top_skill_differences | first=aws,second=snowflake | difference | pct1}} ({{top_skill_differences | first=aws,second=snowflake | ci}}).

A raw gap mixes the skill with who uses it. For Snowflake most of the raw gap is country: the tool is common in the United States, where pay is highest. For AWS, country, experience, role and job details all matter. Spark goes the other way. Its users more often live in lower-paying countries, which hides part of the gap in the raw figure. The step-by-step table is in [method.md](method.md#adjusted-gap).

Confidence that a gap exists among survey respondents is high for AWS, high for Spark in 2023-2024 and medium for Snowflake. For the size of all three it is medium. AWS is clear in every check below, including each survey year alone. Snowflake is clear except in 2025 alone and 2026 alone. Spark is clear in both years it was asked, but cannot be checked after 2024.

Code: [models.py, survey_gaps](../src/skillpay/models.py) · Results: [survey_skill_gaps.csv](../results/survey_skill_gaps.csv), [gap_ladder.csv](../results/gap_ladder.csv)

![Raw and adjusted gaps](img/raw_vs_adjusted.png)

## 2. US job ads agree on the direction, but their gaps are two to five times smaller

Four skills go with higher pay in both sources (same direction, both intervals exclude zero): AWS {{ad_skill_gaps | skill_id=aws | gap | pct1}} ({{ad_skill_gaps | skill_id=aws | ci}}), Spark {{ad_skill_gaps | skill_id=spark | gap | pct1}} ({{ad_skill_gaps | skill_id=spark | ci}}), Snowflake {{ad_skill_gaps | skill_id=snowflake | gap | pct1}} ({{ad_skill_gaps | skill_id=snowflake | ci}}) and BigQuery {{ad_skill_gaps | skill_id=bigquery | gap | pct1}} ({{ad_skill_gaps | skill_id=bigquery | ci}}). R goes with lower pay in both: {{survey_skill_gaps | skill_id=r | gap | pct1}} in the survey ({{survey_skill_gaps | skill_id=r | ci}}) and {{ad_skill_gaps | skill_id=r | gap | pct1}} in ads ({{ad_skill_gaps | skill_id=r | ci}}). The ads sample is {{ad_skill_gaps | skill_id=aws | n | int}} US ads with an employer's yearly pay, 2023.

How much does this agreement prove? Of the 22 skills, {{confirmation_rule | skills_in_both_sources=22 | clear_in_survey | int}} have a clear gap in the survey and {{confirmation_rule | skills_in_both_sources=22 | clear_in_ads | int}} in the ads. If the two lists had nothing to do with each other, about {{confirmation_rule | skills_in_both_sources=22 | expected_if_unrelated | num1}} skills would still agree by chance; {{confirmation_rule | skills_in_both_sources=22 | confirmed | int}} did. That is some support, not proof. Taken alone, the ad results for AWS, Snowflake and BigQuery are fragile. They do not survive the correction for testing 25 skills, and adding hourly jobs lowers AWS to {{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=aws | gap | pct1}} ({{ad_gap_variants | variant=US; hourly pay added at 2080 hours a year,skill_id=aws | ci}}). Spark passes both tests. When only ads of the same company are compared, AWS stays clear ({{ad_gap_variants | variant=US; ads compared within the same company,skill_id=aws | gap | pct1}}, {{ad_gap_variants | variant=US; ads compared within the same company,skill_id=aws | ci}}) but Spark ({{ad_gap_variants | variant=US; ads compared within the same company,skill_id=spark | gap | pct1}}), Snowflake and BigQuery do not. So part of the ad gap is about which companies use these tools.

Country is not the reason why ads show less: among US respondents alone, the survey gap for AWS is {{source_comparison | skill_id=aws | survey_us_gap | pct1}} ({{source_comparison | skill_id=aws | ci survey_us_}}, n = {{source_comparison | skill_id=aws | survey_us_n | int}}). There are other possible reasons, none of which could be tested here. An ad lists the skills of the whole team. Its pay is a range set for the job, while survey pay includes bonuses and shares. And people who use these tools may be stronger in ways the survey does not record; if so, the ad figure is the more cautious guide.

The sources disagree on Databricks ({{survey_skill_gaps | skill_id=databricks | gap | pct1}} in the survey, {{ad_skill_gaps | skill_id=databricks | gap | pct1}} in ads) and differ on Python: {{survey_skill_gaps | skill_id=python | gap | pct1}} in the survey ({{survey_skill_gaps | skill_id=python | ci}}), {{ad_skill_gaps | skill_id=python | gap | pct1}} in ads ({{ad_skill_gaps | skill_id=python | ci}}). In the survey {{decision_guide | skill_id=python | users | int}} of {{decision_guide | skill_id=python | n | int}} people use Python, so there are few non-users to compare with. In ads, Python may mark more technical jobs.

{{block ads_by_role}}

The analyst column looks different from the rest: Python, SQL and Tableau go with higher pay, while AWS is unclear.

Confidence is medium for the direction and low for the size, because this is one country and one year of ads.

Code: [models.py, ad_gaps and compare_sources](../src/skillpay/models.py) · Results: [source_comparison.csv](../results/source_comparison.csv)

![Survey against job ads](img/survey_vs_ads.png)

## 3. The most requested skills show no clear pay gap in the survey, but Python does in US ads

SQL appears in {{decision_guide | skill_id=sql | demand_share | share}} of {{demand_by_skill | country=All countries,role=all,skill_id=sql | ads | int}} data-job ads that list skills. Its adjusted gap is {{survey_skill_gaps | skill_id=sql | gap | pct1}} ({{survey_skill_gaps | skill_id=sql | ci}}, n = {{survey_skill_gaps | skill_id=sql | n | int}}). Azure appears in {{decision_guide | skill_id=azure | demand_share | share}} of ads with a gap of {{survey_skill_gaps | skill_id=azure | gap | pct1}} ({{survey_skill_gaps | skill_id=azure | ci}}). In US ads, Python goes with {{ad_skill_gaps | skill_id=python | gap | pct1}} ({{ad_skill_gaps | skill_id=python | ci}}) and SQL with {{ad_skill_gaps | skill_id=sql | gap | pct1}} ({{ad_skill_gaps | skill_id=sql | ci}}). Excel, which only the ads cover, goes with {{ad_skill_gaps | skill_id=excel | gap | pct1}} ({{ad_skill_gaps | skill_id=excel | ci}}, n = {{ad_skill_gaps | skill_id=excel | n | int}}).

SQL and Python are common requirements. Most survey respondents know both, so the two do not separate people on pay. Job offers include less technical jobs, and there they do to some degree. Excel's lower figure may also mark less technical jobs, which could not be tested; it does not mean that knowing Excel lowers pay.

Confidence is high for Azure, low for the size of any Python or SQL gap (the sources differ) and low for Excel, Power BI and Tableau (one source).

Code: [sql/10_aggregates.sql](../sql/10_aggregates.sql) · Results: [demand_by_skill.csv](../results/demand_by_skill.csv)

![Pay gap against demand](img/pay_vs_demand.png)

## 4. The gap looks similar across countries, but few can show it alone

When information is shared between countries, the AWS gap runs from {{skill_gaps_by_group | skill_id=aws,country=Australia,role=all,experience=all | gap | pct1}} ({{skill_gaps_by_group | skill_id=aws,country=Australia,role=all,experience=all | ci}}, n = {{skill_gaps_by_group | skill_id=aws,country=Australia,role=all,experience=all | country_n | int}}) in Australia to {{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | gap | pct1}} ({{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | ci}}, n = {{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | country_n | int}}) in Poland, and every interval is above zero.

With each country's data alone, only three intervals are above zero: United States {{skill_gaps_single_country | country=United States,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=United States,skill_id=aws | ci}}), United Kingdom {{skill_gaps_single_country | country=United Kingdom,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=United Kingdom,skill_id=aws | ci}}) and Germany {{skill_gaps_single_country | country=Germany,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=Germany,skill_id=aws | ci}}). After correcting for testing 12 countries, only the United States stays clear (corrected p = {{skill_gaps_single_country | country=United States,skill_id=aws | p_holm_countries | num3}}; Germany {{skill_gaps_single_country | country=Germany,skill_id=aws | p_holm_countries | num2}}, United Kingdom {{skill_gaps_single_country | country=United Kingdom,skill_id=aws | p_holm_countries | num2}}). India alone shows {{skill_gaps_single_country | country=India,skill_id=aws | gap | pct1}} ({{skill_gaps_single_country | country=India,skill_id=aws | ci}}), which neither supports nor rules out a gap.

The table for all 12 countries is in the [README](../README.md#by-country). Other skills with a clear overall gap, with users and sample in each country (Spark: 2023-2024 only):

{{block countries_other}}

The next table uses each role's survey answers alone, with users and sample in each cell. For analysts the AWS and Spark gaps are not clear on their own data, so the dashboard's analyst figures for them lean on scientists and engineers. Snowflake ({{skill_gaps_single_role | role=analyst,skill_id=snowflake | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=snowflake | ci}}) and BigQuery ({{skill_gaps_single_role | role=analyst,skill_id=bigquery | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=bigquery | ci}}) are clear for analysts, but rest on {{skill_gaps_single_role | role=analyst,skill_id=snowflake | users | int}} and {{skill_gaps_single_role | role=analyst,skill_id=bigquery | users | int}} users, and only BigQuery passes the correction for testing many skills (corrected p = {{skill_gaps_single_role | role=analyst,skill_id=bigquery | p_holm | num3}}).

{{block roles}}

The pooled figures use data roles only. A second model on {{data_role_interaction | skill_id=aws | n_all | int}} professionals in all roles gives an AWS gap of {{data_role_interaction | skill_id=aws | others_gap | pct1}} for other roles and finds no reliable difference for data roles ({{data_role_interaction | skill_id=aws | difference | pct1}}, {{data_role_interaction | skill_id=aws | difference_low | pct1}} to {{data_role_interaction | skill_id=aws | difference_high | pct1}}).

Confidence is medium, because the country figures assume that countries resemble each other.

Code: [stats.py, PooledSlopes](../src/skillpay/stats.py) · Results: [skill_gaps_by_group.csv](../results/skill_gaps_by_group.csv), [skill_gaps_single_country.csv](../results/skill_gaps_single_country.csv)

![AWS gap by country](img/aws_by_country.png)

## 5. Advertised demand is lower than a year ago in Germany and Australia, slightly lower in the United Kingdom and Canada

The "Data & Analytics" index, averaged over the four weeks to 29 November 2026 and compared with the same weeks a year earlier, changed by {{demand_trend | country=DE | change_52w | pct1}} in Germany, {{demand_trend | country=GB | change_52w | pct1}} in the United Kingdom, {{demand_trend | country=AU | change_52w | pct1}} in Australia, {{demand_trend | country=CA | change_52w | pct1}} in Canada (slightly lower) and {{demand_trend | country=US | change_52w | pct1}} in the United States (about the same). The size depends on the period. With 13-week averages Germany is {{demand_trend | country=DE | change_52w_13_week_average | pct}} and the United Kingdom {{demand_trend | country=GB | change_52w_13_week_average | pct}}; with the last week alone they are {{demand_trend | country=DE | change_52w_last_week | pct}} and {{demand_trend | country=GB | change_52w_last_week | pct}}, because the index fell quickly in November.

For the week of 15 February 2027 the forecast is {{forecast | country=DE,horizon=12 | forecast | num1}} for Germany (95% range {{forecast | country=DE,horizon=12 | low95 | num1}} to {{forecast | country=DE,horizon=12 | high95 | num1}}; now {{demand_trend | country=DE | index | num1}}) and {{forecast | country=US,horizon=12 | forecast | num1}} for the United States ({{forecast | country=US,horizon=12 | low95 | num1}} to {{forecast | country=US,horizon=12 | high95 | num1}}; now {{demand_trend | country=US | index | num1}}).

Only in Germany did a model clearly beat "no change", both since 2022 ({{forecast_backtest | country=DE,model=damped smoothing | error_vs_baseline | pct}} error) and in the last 52 weeks ({{forecast_backtest | country=DE,model=damped smoothing | error_vs_baseline_last_year | pct}}). In the United States a model was better during the large fall of 2022-2023 but not in the last 52 weeks, so "no change" is published there and in the other three countries. The model was chosen and scored on the same past dates ({{forecast_backtest | country=DE,model=last value | origins | int}} forecast dates per country since 2022), so its advantage may be slightly overstated.

Confidence is high that Germany is lower, medium for the United Kingdom and for Australia (a volatile series with large revisions), and low for Canada. It is medium for the German forecast and low for the others. The index covers the occupation, not single skills, and past values are revised.

Code: [forecast.py](../src/skillpay/forecast.py) · Results: [demand_trend.csv](../results/demand_trend.csv), [forecast_backtest.csv](../results/forecast_backtest.csv)

![Demand index and forecast](img/demand_forecast.png)

## Robustness checks

{{block robustness}}

AWS stays clear in every check, and Spark in every check that can be made. Snowflake is unclear in 2025 alone and 2026 alone, but clear in the two years together. BigQuery is weaker: unclear among full-time employees, in 2024 alone and in 2026 alone. Kubernetes is unclear in 2026 alone; R in 2023 alone and 2026 alone. Industry and management role explain little of any gap.

Leaving out role, company size and work setting raises the AWS gap to {{robustness | variant=Without controls for role; company size and work setting,skill_id=aws | gap | pct1}}. If a skill helps people move into better-paid roles or companies, the main figure leaves that part out.
