# Decision guide

Three steps, then the evidence for all 25 skills. For your own country and experience, use the [dashboard](index.html).

1. **Cover the basics of your role first.** That is SQL and Python for everyone, plus Excel, Tableau or Power BI for analysts. The survey shows no clear pay gap for SQL or Python, but US analyst ads that name them offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | abs}} and {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more.
2. **Then pick one tool by role.**
   - Data engineer: AWS or Spark.
   - Data scientist or ML engineer: AWS.
   - Analyst: check demand before anything else. Snowflake ({{skill_gaps_single_role | role=analyst,skill_id=snowflake | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=snowflake | range}}) and BigQuery ({{skill_gaps_single_role | role=analyst,skill_id=bigquery | gap | pct}}, {{skill_gaps_single_role | role=analyst,skill_id=bigquery | range}}) go with higher pay among analysts, but on only {{skill_gaps_single_role | role=analyst,skill_id=snowflake | users | int}} and {{skill_gaps_single_role | role=analyst,skill_id=bigquery | users | int}} people, and under 5% of analyst ads name either.
3. **Let local ads break the tie.** The pay gaps of AWS, Spark and Snowflake cannot be told apart. If your employer or region runs on Azure, that may matter more than any of these averages.

No country listed for you? Fewer than 100 data professionals answered there. Use the all-countries figure with extra care.

## Three worked examples

{{block examples}}

## All 25 skills

The gap compares people, or ads, that are similar in country, role, experience and other skills. It is not the raise you would get. The rules for the groups are in [decisions](decisions.md#decision-guide-thresholds).

{{block decisions}}

BigQuery is confirmed by both sources, but few ads name it. Kubernetes is clear in the survey and not in ads. R goes with lower pay in both, yet it is still a common requirement for data scientists.

<!-- note 1: Almost none of the Polish AWS users are junior analysts, and AWS shows no clear gap in US analyst ads. Python is the better first step: a third of Polish analyst ads name it. -->
<!-- note 2: US engineer ads show no clear AWS gap ({{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | gap | pct}}, {{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | range}}), so this rests on the survey. Germany advertises fewer data jobs than a year ago, so timing may matter more than a skill, and German engineer ads name Azure even more often than AWS. -->
<!-- note 3: At this level pay depends on the employer and on shares, which the survey does not separate. US ads show a much smaller Spark gap ({{ad_skill_gaps | skill_id=spark | gap | pct}}), and the Spark figure is from 2023-2024. -->
