# In a job offer, one data tool is worth a few percent

**When you set pay, treat AWS, Spark or Snowflake as worth {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}}. Set the rest by role, country and experience.**

{{chart pay_gap | Pay gaps for nine skills among all people and among similar people}}

*Pale bar: all users against all others. Solid bar: people with a similar country, role, experience and other skills. Thin line: likely range.*

## What I found

- Snowflake users earn {{survey_skill_gaps | skill_id=snowflake | raw_gap | abs}} more than other data professionals worldwide, mostly because many of them work in the US. Among similar people the gap is {{survey_skill_gaps | skill_id=snowflake | gap | abs}}. For AWS it falls from {{survey_skill_gaps | skill_id=aws | raw_gap | abs}} to {{survey_skill_gaps | skill_id=aws | gap | abs}} (likely {{survey_skill_gaps | skill_id=aws | low | abs}} to {{survey_skill_gaps | skill_id=aws | high | abs}}; {{survey_skill_gaps | skill_id=aws | n | int}} survey answers, 2023-2026).
- US job ads from 2023 that name one of the three tools offer only {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}} more. Ads show offers. The survey shows what people earn in total.
- Example: a US data engineer on {{offer_example | skill_id=snowflake | median | usd}}. The unadjusted gap among US engineers suggests about {{offer_example | skill_id=snowflake | raw_usd | usd}} extra for Snowflake. Their job ads suggest about {{offer_example | skill_id=snowflake | ads_usd | usd}} ({{offer_example | skill_id=snowflake | ads_usd_low | usd}} to {{offer_example | skill_id=snowflake | ads_usd_high | usd}}).

## What to do

- **If you hire:** start from the [pay ranges](pay_ranges.md). Go higher for a tool only if you have seen a shortage yourself.
- **If you choose what to learn:** Data engineers and data scientists who know SQL and Python should look at AWS or Spark next. Analysts should start with SQL and Python, because only {{demand_by_skill | country=All countries,role=analyst,skill_id=aws | share | share}} of analyst ads name AWS. The [dashboard](index.html) shows your own profile.

## What could be wrong

- These are gaps between groups. People who use the tools may be stronger or work for better employers, so learning a tool may not bring the same difference.
- Survey answers come from volunteers, and Spark was last asked about in 2024.
- The ad figures are weak: after correcting for testing 25 skills, only Spark of the three is still clear.
- Only the United States shows the AWS gap firmly on its own data.
