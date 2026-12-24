# Pay ranges for hiring managers

Use this page to check a range you already have in mind. Start with the row for your country and role, then the column for the experience you need. If that cell says "not enough data", use "all levels" and widen the range. Then check it against current local salary data, because many of these answers are two or three years old.

Role, country and experience move pay far more than any single tool. In US ads, similar jobs that name AWS, Spark or Snowflake offer only {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}} more. Going above that needs a further reason, such as a proven shortage in your own hiring.

## In US dollars

Middle half of yearly pay before tax reported by employees (25th percentile - **median** - 75th percentile), in thousands of June 2026 US dollars. Rows with fewer than 30 people at all levels together are not shown.

{{block ranges}}

## In local currency

Pay as reported in local currency, moved to June 2026 with local consumer prices, in thousands. It can differ from the dollar table above, which also contains exchange-rate changes. Australia has no monthly price index in the World Bank data, so US prices are used there. The last column says how recent the answers are.

{{block ranges_local}}

## Limits

- Self-reported totals from volunteers, including bonuses. Self-employed people are left out.
- {{audit_survey_funnel | survey_year=2023 | usable | int}} of all {{survey_skill_gaps | skill_id=aws | n | int}} answers are from 2023 and {{audit_survey_funnel | survey_year=2026 | usable | int}} from 2026. Older pay is moved to June 2026 with consumer prices, not with wage growth.
- Groups of 30 to 50 people are rough. Where a more experienced group shows lower pay, the groups are small or mixed; do not read it as a real drop.
- Survey country levels rank closely with official 2022 earnings of "Professionals" (rank correlation {{eurostat_cross_check | country=Germany | rank_correlation | num2}} over {{eurostat_cross_check | country=Germany | countries | int}} European countries). That official group is much wider than data roles.
