# Pay ranges for hiring managers

Use this page to check a range you already have in mind. Find the row for your country and role, then the column for the experience you need. If a cell says "not enough data", use "all levels" and widen the range. Compare it with current local salary data as well, because many of these answers are two or three years old.

**Set the range by role, country and experience. Treat a single tool as a few percent at most.** Similar US jobs that name AWS, Spark or Snowflake offer only {{ad_skill_gaps | skill_id=snowflake | gap | abs}} to {{ad_skill_gaps | skill_id=spark | gap | abs}} more. The survey gap of about 10% compares what people earn in total, including what they bring besides the tool; the ad figure is closer to what you are deciding, an offer. Going above that needs another reason, such as a shortage you have seen in your own hiring.

## In US dollars

Yearly pay before tax reported by employees, in thousands of June 2026 US dollars. Each cell shows the 25th percentile, the **median** and the 75th percentile. Rows with fewer than 30 people are left out.

{{block ranges}}

## In local currency

The same percentiles for pay as reported, in thousands, moved to June 2026 with local consumer prices. The figures can differ from the dollar table, which also contains exchange-rate changes. Australia has no monthly price index in the World Bank data, so US prices are used there.

{{block ranges_local}}

## Limits

- Self-reported totals from volunteers, including bonuses. Self-employed people are left out.
- {{audit_survey_funnel | survey_year=2023 | usable | int}} of all {{survey_skill_gaps | skill_id=aws | n | int}} answers are from 2023 and {{audit_survey_funnel | survey_year=2026 | usable | int}} from 2026. Older pay is moved to June 2026 with consumer prices, not with wage growth.
- Groups of 30 to 50 people are rough. If a more experienced group shows lower pay, blame the small groups before you believe it.
- Survey country levels rank closely with official 2022 earnings of "Professionals" (rank correlation {{eurostat_cross_check | country=Germany | rank_correlation | num2}} over {{eurostat_cross_check | country=Germany | countries | int}} European countries). That official group is much wider than data roles.
