# Decision guide

Three steps, then the evidence for all 25 skills. For your own country and experience, use the [dashboard](index.html).

1. **Cover the basics of your role first.** That is SQL and Python for everyone, plus Excel, Tableau or Power BI for analysts. The survey shows no clear pay gap for SQL or Python, but US analyst ads that name them offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=sql | gap | abs}} and {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more.
2. **Then pick a tool for pay, if your role has one.** Engineers: AWS or Spark. Data scientists and ML engineers: AWS. Analysts: none.
3. **Let local ads break the tie.** The pay gaps of AWS and Spark cannot be told apart. If your employer or region runs on Azure, that may matter more than any of these averages.

No country listed for you? Fewer than 100 data professionals answered there. Use the all-countries figure with extra care.

## Which tool for which role?

A tool gets a "yes" if people in the role show a clear gap of at least 5% on their own answers, also after correcting for testing 22 skills, and at least 5% of ads for the role name it. The dashboard and the examples below use the same rule with the ads of your country.

{{block roles}}

BigQuery among analysts looks tempting, but the figure rests on {{skill_gaps_single_role | role=analyst,skill_id=bigquery | users | int}} people.

## Three worked examples

{{block examples}}

## All 25 skills

The gap compares people, or ads, that are similar in country, role, experience and other skills. It is not the raise you would get. The rules for the groups are in [decisions](decisions.md#decision-guide-thresholds).

{{block decisions}}

Python has the largest gap of all skills in US ads and none in the survey, so its class says only that a gap above 10% is unlikely. BigQuery is clear in both sources, but few ads name it. Kubernetes is clear in the survey and not in ads. R goes with lower pay in both, yet it is still a common requirement for data scientists.

<!-- note 1: AWS users in Poland earn {{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | gap | abs}} more than similar people ({{skill_gaps_by_group | skill_id=aws,country=Poland,role=all,experience=all | range}}), but almost none of them are junior analysts. Analysts alone show no clear AWS gap, and neither do US analyst ads. Python is the best documented step: US analyst ads that name it offer {{ad_gap_variants | variant=US; analyst ads only,skill_id=python | gap | abs}} more. -->
<!-- note 2: US engineer ads show no clear AWS gap ({{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | gap | pct}}, {{ad_gap_variants | variant=US; engineer ads only,skill_id=aws | range}}), so this rests on the survey. Germany advertises fewer data jobs than a year ago, so timing may matter more than a skill, and German engineer ads name Azure even more often than AWS. -->
<!-- note 3: At this level pay depends on the employer and on shares, which the survey does not separate. US data scientist ads show a smaller AWS gap ({{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | gap | pct}}, {{ad_gap_variants | variant=US; scientist ads only,skill_id=aws | range}}). More of these ads name Spark, but scientists alone show no clear Spark gap ({{skill_gaps_single_role | role=scientist,skill_id=spark | range}}). -->
