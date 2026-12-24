# Decision guide

Read the four steps, then find your group in the table. For your own country, role and experience use the [dashboard](index.html).

1. If you are missing a common requirement for your role, learn that first. That means SQL and Python for everyone, and Excel, Tableau or Power BI for analysts. The survey shows no clear pay gap for SQL and Python, but US analyst ads that name them offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | abs}} and {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more.
2. If you have the basics, choose from AWS, Spark and Snowflake. Their pay gaps cannot be told apart, so take the one that ads in your country and role name most often.
3. If you are an analyst, check the demand first. For analysts alone, the survey shows no clear gap for AWS ({{skill_gaps_single_role | role=analyst,skill_id=aws | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=aws | ci}}), nor for Spark, so those figures lean on scientists and engineers. Snowflake ({{skill_gaps_single_role | role=analyst,skill_id=snowflake | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=snowflake | ci}}) and BigQuery ({{skill_gaps_single_role | role=analyst,skill_id=bigquery | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=bigquery | ci}}) are clear, but rest on only {{skill_gaps_single_role | role=analyst,skill_id=snowflake | users | int}} and {{skill_gaps_single_role | role=analyst,skill_id=bigquery | users | int}} users. In France, Italy, the Netherlands and the United Kingdom, none of the three reaches 5% of analyst ads (AWS in France: {{demand_by_skill | country=France,role=analyst,skill_id=aws | share | share1}}). There, these skills mainly make sense if you want to move towards data engineering.
4. If your country is not listed, the survey has fewer than 100 data professionals there. Use the all-countries figure with extra care.

## All 25 skills

"Adjusted gap" compares people (or ads) that are similar in country, role, experience and other skills. It is not the pay rise you would get from learning the skill. The rules behind the groups are in [decisions.md](decisions.md#decision-guide-thresholds).

{{block decisions}}

BigQuery is confirmed in both sources but is named in under 5% of ads in most countries. Kubernetes is clear in the survey, not in ads. R goes with lower pay in both sources, but it is still a common requirement.

## By country

The AWS gap, demand and trend for each of the 12 countries are in the [README](../README.md#by-country).

## Three worked examples

{{block examples}}

## For hiring managers

Set the range by role, experience and country first, and treat a single tool as an adjustment of a few percent at most. Ranges in US dollars and local currency are in [pay_ranges.md](pay_ranges.md).

<!-- note 1: Almost none of the 50 Polish AWS users are junior analysts, and on Polish data alone the result is not clear. Few analyst ads in Poland name AWS, and AWS shows no clear gap in US analyst ads. Python may open more doors: it is in a third of Polish analyst ads, and US analyst ads that name it offer about 6% more. The gap may also reflect stronger candidates rather than the tool. -->
<!-- note 2: US data engineer ads show no clear gap for AWS alone ({{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | gap | pct}}, {{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | ci}}), so the evidence rests on the survey. German demand for data roles is falling, so timing and job security may matter more than a skill. The Spark figure is from 2023-2024. If your employer uses Azure, which German engineer ads name most, AWS may be less useful than these averages suggest. -->
<!-- note 3: At this level pay depends on employer and on shares, which the survey does not separate. US ads show a much smaller Spark gap (about 3%). The Spark figure is from 2023-2024. -->
