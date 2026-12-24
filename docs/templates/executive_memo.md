# AWS, Spark and Snowflake go with about 10% higher pay

**Data engineers and data scientists who know SQL and Python should look at AWS or Spark next. Analysts should cover SQL and Python first, because few analyst ads name the better-paid tools.**

{{chart pay_gap | Pay gaps for nine skills among all people and among similar people}}

*Pale bar: all users against all others. Solid bar: people with a similar country, role, experience and other skills. Thin line: likely range.*

## Why

- Most of the raw gap is about who uses a tool. AWS users earn {{survey_skill_gaps | skill_id=aws | raw_gap | abs}} more than others, but {{survey_skill_gaps | skill_id=aws | gap | abs}} more than similar people (likely {{survey_skill_gaps | skill_id=aws | low | abs}} to {{survey_skill_gaps | skill_id=aws | high | abs}}; {{survey_skill_gaps | skill_id=aws | n | int}} survey answers, 2023-2026).
- US job ads from 2023 point the same way but show only {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}}. They show offers, the survey shows total earnings.
- The advice depends on demand in your role. AWS is named in {{demand_by_skill | country=All countries,role=engineer,skill_id=aws | share | share}} of data engineer ads and {{demand_by_skill | country=All countries,role=analyst,skill_id=aws | share | share}} of analyst ads.
- US analyst ads that name SQL or Python offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | abs}} and {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more. The survey does not confirm this.

## What could be wrong

- These are gaps between groups. People who use the tools may be stronger, or work for better employers. Learning the tool may not bring the same difference.
- Survey answers come from volunteers, and Spark was last asked about in 2024.
- Only the United States shows the AWS gap firmly on its own data.
- Fewer data jobs are advertised than a year ago in Germany ({{demand_trend | country=DE | change_52w | pct}}) and the United Kingdom ({{demand_trend | country=GB | change_52w | pct}}). The United States is about the same ({{demand_trend | country=US | change_52w | pct}}).

## What to do

- **Data professionals:** open the [dashboard](index.html), enter your profile, and look at the range before the number.
- **Hiring managers:** set pay by role, country and experience, starting from the [pay ranges](pay_ranges.md). Treat one of these tools as worth 2% to 3%, not 10%, and never the {{survey_skill_gaps | skill_id=snowflake | raw_gap | abs}} a raw salary table shows for Snowflake.
