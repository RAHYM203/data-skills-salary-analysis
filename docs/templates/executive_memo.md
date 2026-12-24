# Which data skill goes with higher pay?

If you can learn one skill this year, choose from AWS, Apache Spark and Snowflake, and pick the one that job ads in your country and role ask for most. For data engineers and data scientists that is usually AWS or Spark. If you are an analyst without SQL, Python or a reporting tool such as Power BI, learn those first: ads ask for them far more often.

## Evidence

- Users of these three skills earn about 10% more than people who do not, after adjusting for country, experience, role and other factors. For AWS the gap is {{survey_skill_gaps | skill_id=aws | gap | abs}}, likely range {{survey_skill_gaps | skill_id=aws | low | abs}} to {{survey_skill_gaps | skill_id=aws | high | abs}}, from {{survey_skill_gaps | skill_id=aws | n | int}} survey answers, 2023-2026. Without that adjustment it looked like {{survey_skill_gaps | skill_id=aws | raw_gap | abs}}.
- US job ads show a smaller gap, {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}}. Ads for data engineers alone show no clear AWS gap.
- Python and SQL show no clear gap in the survey, but US analyst ads that name them offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} and {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | abs}} more (ranges {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | low | abs}} to {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | high | abs}}, {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | low | abs}} to {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | high | abs}}).
- In 2023, {{demand_by_skill | country=All countries,role=engineer,skill_id=aws | share | share}} of data engineer ads worldwide named AWS, but only {{demand_by_skill | country=All countries,role=analyst,skill_id=aws | share | share}} of analyst ads.
- Fewer data jobs are advertised than a year ago in Germany ({{demand_trend | country=DE | change_52w | pct}}) and slightly fewer in the United Kingdom ({{demand_trend | country=GB | change_52w | pct}}). The United States is about the same ({{demand_trend | country=US | change_52w | pct}}).

## Risks

- People who use these tools may differ in ways the survey does not record, such as ability or the quality of their employer. Learning the tool may not bring the same difference.
- Survey answers come from volunteers. Spark was last asked about in 2024.
- Only the United States shows the AWS gap clearly on its own data. Results for other countries lean on shared data.

## What to do next

Data professionals can open the [dashboard](index.html), choose their country, role and experience, and check the range before the number.

Hiring managers should not add {{survey_skill_gaps | skill_id=snowflake | raw_gap | abs}} for Snowflake because raw salary tables show it. Set the range by role, experience and country first, then treat a skill as a small adjustment. See [pay ranges](pay_ranges.md).
