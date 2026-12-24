# Data quality

What the data can answer, what was wrong with it, and what I did about it. Counts come from [sql/10_audit.sql](../sql/10_audit.sql).

## The five problems that mattered most

| Problem | Size | What I did | Effect if ignored |
| --- | --- | --- | --- |
| US job ads filed under "Sudan", because the country column copies the search location | {{audit_ads_overview | item=Filed under Sudan, moved to United States | n | int}} ads | Moved to the United States. {{audit_ads_place_check | filed_under=Sudan | names_us_place | int}} name a US place and none names Sudan; {{audit_ads_place_check | filed_under=Sudan | names_no_place | int}} name no place and came through the same search. No other country has this fault ([check](../results/audit_ads_place_check.csv)) | Sudan would look like a leading data market |
| Most advertised pay outside the US comes from one website and looks calculated, not offered | {{audit_ads_estimated_pay | area=All other countries,estimated_pay_site=True | ads_with_yearly_pay | int}} of {{audit_ads_pay_outside_us | area=Outside the United States | yearly_pay | int}} yearly figures ({{audit_ads_pay_outside_us | area=Outside the United States | share_from_ai_jobs | share}}) | Left out everywhere, including {{audit_ads_estimated_pay | area=United States,estimated_pay_site=True | ads_with_yearly_pay | int}} US ads from that site | A website's guesses would count as employers' offers |
| Monthly pay entered as yearly pay | All roles: {{audit_pay_extremes | survey_year=2023 | below_country_eighth | int}} answers in 2023, {{audit_pay_extremes | survey_year=2026 | below_country_eighth | int}} in 2026 | Removed when pay is more than 8 times below the country median. Not multiplied by 12, because nobody can tell which are monthly | Tested: gaps stay clear with a factor of 4 or no rule |
| Many people do not state pay | See the table below | Not filled in. Checked by giving more weight to people like those who stay silent | AWS moves from {{survey_skill_gaps | skill_id=aws | gap | pct1}} to {{robustness | variant=Weighted by how likely people are to state pay,skill_id=aws | gap | pct1}} |
| Library question dropped in 2025 (Spark, pandas, PyTorch, scikit-learn, Hadoop) | No data for 2025-2026 | Modelled on 2023-2024 and labelled | Missing answers would look like "nobody uses Spark" |

### How do I know the pay outside the US is calculated?

It is my inference; the dataset does not say so. The ten most common values cover {{audit_ads_estimated_pay | area=All other countries,estimated_pay_site=True | share_in_10_most_common_values | share}} of the site's yearly figures outside the US. The same amounts turn up everywhere: exactly 147,500 USD in {{audit_ads_repeated_values | pay_year=147500.0 | countries | int}} countries. Employers in India, Poland and Portugal do not offer identical dollar salaries.

## What the data can answer

| Question | Answer |
| --- | --- |
| Do people who use a skill earn more than similar people who do not? | Yes, as an association among Stack Overflow respondents in data roles |
| Does it hold in my country? | Partly. 12 countries have at least 100 usable answers, and most still need help from the others |
| Does it hold for my exact country, role and experience? | Only roughly. Such a group holds a few to a few dozen people |
| Do employers offer more for a skill? | Only for the United States in 2023 |
| Which skills do ads ask for? | Yes, by role and country, for 2023 |
| Is demand for data jobs rising or falling? | Yes for five countries, as an index for the whole occupation |
| Does learning a skill raise pay? | No. That needs data that follows the same people over time |

## Survey

From all responses to usable data professionals:

{{block funnel}}

Share of working respondents who do not state pay:

{{block missing_pay}}

Among data roles this runs from {{audit_pay_missing_by_country | country=France | share_without_pay | share}} in France to {{audit_pay_missing_by_country | country=India | share_without_pay | share}} in India ([all countries](../results/audit_pay_missing_by_country.csv)). AWS users leave pay out a little less often than others:

{{block missing_by_aws}}

<details><summary>Smaller survey problems</summary>

| Problem | Treatment | Could it change a conclusion? |
| --- | --- | --- |
| Pay under 1,000 or over 1,000,000 USD (2026: {{audit_pay_extremes | survey_year=2026 | under_1k | int}} and {{audit_pay_extremes | survey_year=2026 | over_1m | int}} of {{audit_pay_extremes | survey_year=2026 | workers_with_pay | int}} workers with pay, all roles) | Removed | No, see the [checks](findings.md#does-it-depend-on-how-it-is-measured) |
| Paid in another currency than the country's ({{audit_currency | survey_year=2023 | paid_in_other_currency | int}} data-role answers in 2023, {{audit_currency | survey_year=2026 | paid_in_other_currency | int}} in 2026) | Kept, with Stack Overflow's dollar figure. For purchasing power it is turned into local currency at the survey's rate | No |
| Databricks first asked in 2024 | Modelled on 2024-2026 | Smaller sample |
| "Years coding professionally" dropped in 2025 | Total work experience where stated, otherwise professional coding years | Little: for 2024 respondents who gave both, the median difference is zero |
| Full-time and part-time no longer separated from 2025 | Employees who are not full-time students and report no paid work under 30 hours count as full-time | Little |
| "AI/ML engineer" became its own role in 2025 | Joined with data scientist, as in the 2023-2024 option | No, tested by leaving them out |
| Some people stop before the tool questions in 2025-2026 | Left out: a blank is "unknown", not "does not use it" | Possibly, if people who stop early differ |
| The same person may answer in several years | Cannot be detected. Each year is also modelled alone | Intervals may be slightly too narrow |
| Exact copies of an answer in data roles | None found | No |

</details>

## Job ads

{{block ads_pay}}

<details><summary>Smaller problems in the ads</summary>

| Problem | Size | Treatment |
| --- | --- | --- |
| Few ads state pay | {{audit_ads_pay_by_country | country=United States | share_with_pay | share1}} of US ads, under 4% elsewhere (countries with 2,000 or more ads) | Pay analysis limited to the US. Ads with pay are a selected group, led by states with pay-disclosure laws |
| Repeated ads | {{audit_ads_overview | item=Repeated ads removed (data roles) | n | int}} in data roles | One copy kept per company, title, place and skill list, preferably one that states pay. Without the ads whose first copy gave no pay, the AWS gap is {{ad_gap_variants | variant=US; without ads whose first copy gave no pay,skill_id=aws | gap | pct1}} instead of {{ad_skill_gaps | skill_id=aws | gap | pct1}} |
| No skills listed | {{audit_ads_overview | item=No skills listed | n | int}} ads | Left out of skill shares and the pay model, because an empty list may mean that no skill was recognised |
| No clear place, mostly remote | {{audit_ads_overview | item=Location is "Anywhere" or empty | n | int}} ads | Kept in worldwide figures, left out of country figures |
| Hourly pay | {{audit_ads_overview | item=Hourly pay stated | n | int}} ads | Left out, then added at 2,080 hours a year as a check. The AWS and BigQuery gaps are no longer clear, Spark and Snowflake are |

</details>

## Demand index

| Check | Result |
| --- | --- |
| Gaps | None: every day from 1 February 2020 to 4 December 2026 is present |
| Coverage | "Data & Analytics" for the US, UK, Germany, Canada and Australia. France only has "Software Development", so it gets no forecast |
| Largest weekly move | Australia {{audit_demand_series | country_code=AU,sector=Data & Analytics | largest_weekly_log_move | num2}} on the log scale, about a quarter; Germany {{audit_demand_series | country_code=DE,sector=Data & Analytics | largest_weekly_log_move | num2}} |
| Revisions | Against the file published a year earlier, past values moved by {{audit_demand_series | country_code=AU,sector=Data & Analytics | mean_revision_points | num1}} points on average in Australia, {{audit_demand_series | country_code=CA,sector=Data & Analytics | mean_revision_points | num1}} in Canada and {{audit_demand_series | country_code=US,sector=Data & Analytics | mean_revision_points | num1}} in the US, so backtests on today's file look slightly too good |

## Prices and official statistics

- Purchasing-power factors end in 2025. For 2026 they are moved forward with monthly consumer prices. Australia, New Zealand, Serbia and Ukraine have no such prices, so their 2025 factor is kept.
- 49 countries are mapped by name. Everyone else is kept as "Other countries" without a purchasing-power figure. These countries also share one median for the pay limit, which is crude. Leaving them out moves the AWS gap from {{survey_skill_gaps | skill_id=aws | gap | pct1}} to {{robustness | variant=Without countries that share one pay limit,skill_id=aws | gap | pct1}}.
- Survey pay ranks 16 European countries almost as official earnings do (rank correlation {{eurostat_cross_check | country=Germany | rank_correlation | num2}}). The official figure is Eurostat's average for all "Professionals" in 2022, a much wider group.

## Sources

{{block sources}}

Addresses, download dates and checksums are in [data/manifest.csv](../data/manifest.csv), licence terms in [DATA_LICENCES.md](../DATA_LICENCES.md). The older Indeed file is used only to measure revisions, the Eurostat job-ad share only as background in the dashboard.
