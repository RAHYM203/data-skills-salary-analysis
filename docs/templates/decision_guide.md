# Decision guide

Three steps, then the evidence for all 25 skills. For your own country and experience, use the [dashboard](index.html).

1. **Cover the basics of your role first.** That is SQL and Python for everyone, plus Excel, Tableau or Power BI for analysts. US analyst ads that name Excel offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=excel | gap | abs}} less than similar ads, so treat it as a way to qualify, not to earn more. US analyst ads that name SQL or Python offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | abs}} and {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more, but the survey shows no clear gap for either.
2. **Then pick a tool that is common in your role and goes with higher pay.** Engineers: AWS or Spark, then Snowflake. Data scientists and ML engineers: AWS or Spark. Analysts: no such tool.
3. **Let local ads break the tie.** The pay gaps of these tools cannot be told apart. If your employer or region runs on Azure, that may matter more than any of these averages.

No country listed for you? Fewer than 100 data professionals answered there. Use the all-countries figure with extra care.

## Which tool for which role?

A tool gets a "yes" if it goes with higher pay in both the survey and US ads, for all data roles together, and at least 15% of ads for the role name it. The dashboard and the examples below apply the same rule to the ads of your country. Each cell also shows the two pay gaps inside that role alone.

{{block role_advice}}

Demand decides here, because the gaps do not clearly differ between roles. Of 15 comparisons one stands out before correction, BigQuery for analysts against engineers, and none after it ([role_differences.csv](../results/role_differences.csv)). BigQuery for analysts rests on {{skill_gaps_single_role | role=analyst,skill_id=bigquery | users | int}} people.

Some of the "yes" cells are weak on their own: AWS and Spark are not clear in engineer ads, and Spark is not clear among scientists in the survey. That is why AWS comes first for scientists, although ads name both about equally often.

### What if the 15% rule were different?

The cut-off is a judgement, so here is the advice under five of them:

{{block cutoffs}}

## Three worked examples

{{block examples}}

## All 25 skills

The gap compares people, or ads, that are similar in country, role, experience and other skills. It is not the raise you would get. The rules for the groups are in [decisions](decisions.md#decision-guide-thresholds).

{{block decisions}}

Databricks has no clear answer because the survey and the ads contradict each other. Python is the second most requested skill; US ads show a gap for it, the survey does not. BigQuery is clear in both sources, but few ads name it. Kubernetes is clear in the survey and not in ads. R goes with lower pay in both, yet it is still a common requirement for data scientists.

<!-- note 1: AWS users in Poland earn {{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | gap | abs}} more than similar people ({{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | range}}), but only {{demand_by_skill | country=Poland,role=analyst,skill_id=aws | share | share}} of Polish analyst ads name AWS and almost none of its users there are junior analysts. Python is the best documented step: US analyst ads that name it offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more. -->
<!-- note 2: US engineer ads show no clear gap for either tool (AWS {{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | gap | pct}}, Spark {{ad_gap_variants | variant=US; engineer ads only,skill_id=spark | gap | pct}}), so this rests on the survey. Germany advertises fewer data jobs than a year ago, so timing may matter more than a skill, and German engineer ads name Azure even more often than AWS. -->
<!-- note 3: At this level pay depends on the employer and on shares, which the survey does not separate. US data scientist ads show smaller gaps for both tools (AWS {{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | gap | pct}}, Spark {{ad_gap_variants | variant=US; scientist ads only,skill_id=spark | gap | pct}}). In the survey scientists alone are clear for AWS ({{skill_gaps_single_role | role=scientist,skill_id=aws | range}}) but not for Spark ({{skill_gaps_single_role | role=scientist,skill_id=spark | range}}), so AWS comes first. -->
