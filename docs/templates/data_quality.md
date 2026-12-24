# Data quality

## What the data can answer

| Question | Can the data answer it? |
| --- | --- |
| Do people who use skill X earn more than similar people who do not? | Yes, for data roles worldwide, as an association among Stack Overflow respondents. |
| Does this hold in my country? | Partly. 12 countries have at least 100 usable data-role answers. Most still need help from the other countries' data. |
| Does it hold for my exact country, role and experience? | Only roughly. These cells hold a few to a few dozen people. |
| Do employers advertise more pay for skill X? | Yes for the United States in 2023. Not elsewhere, because pay in ads outside the US is mostly not the employer's figure. |
| Which skills do ads ask for? | Yes, for 2023, by role and country. |
| Is demand for data roles rising or falling? | Yes for five countries, as an index. Not for a single skill, and not for Poland, India, France or others. |
| Does learning a skill raise pay? | No. This needs data that follows the same people over time. |
| Do Excel, Power BI, Tableau or Airflow go with higher pay across countries? | No. The survey does not ask about them. Only US ads mention them. |

## Survey

Data roles are a small part of the survey, and many people do not state pay. This is how many answers remain after each step:

{{block funnel}}

Share of working respondents who do not state pay:

{{block missing_pay}}

By country the share among data roles runs from {{audit_pay_missing_by_country | country=France | share_without_pay | share}} in France to {{audit_pay_missing_by_country | country=India | share_without_pay | share}} in India ([full table](../results/audit_pay_missing_by_country.csv)).

AWS users leave out their pay slightly less often than others:

{{block missing_by_aws}}

| Problem | Size | Treatment | Could it change a conclusion? |
| --- | --- | --- | --- |
| Pay not stated | See table above | Left out, not filled in | Possibly. Who answers differs a little by skill (table above). Whether people hide pay because it is low or high cannot be tested. |
| Pay under 1,000 or over 1,000,000 USD | 2026: {{audit_pay_extremes | survey_year=2026 | under_1k | int}} and {{audit_pay_extremes | survey_year=2026 | over_1m | int}} of {{audit_pay_extremes | survey_year=2026 | workers_with_pay | int}} workers with pay, all roles | Removed | No, see robustness checks |
| Pay more than 8 times below the country median, typical of monthly pay entered as yearly | 2023: {{audit_pay_extremes | survey_year=2023 | below_country_eighth | int}}; 2026: {{audit_pay_extremes | survey_year=2026 | below_country_eighth | int}}, all roles | Removed, not multiplied by 12, because there is no way to know which are monthly | No. A factor of 4, no country rule, and capping give the same picture |
| Pay in a currency other than the country's | {{audit_currency | survey_year=2023 | paid_in_other_currency | int}} data-role answers in 2023, {{audit_currency | survey_year=2026 | paid_in_other_currency | int}} in 2026 | Kept. Stack Overflow's USD figure is used; for purchasing power it is turned into the country's own currency at the survey's rate | No |
| Library question removed in 2025 (pandas, Spark, PyTorch, scikit-learn, Hadoop) | No data for 2025-2026 | Modelled on 2023-2024 only and labelled | Yes: whether these gaps still hold is unknown |
| Databricks first asked in 2024 | 2024-2026 only | Modelled on those years | Smaller sample |
| Experience question changed: "years coding professionally" dropped in 2025 | All years | Total work experience is used when stated, otherwise professional coding years | Little: among 2024 respondents who gave both, the median difference is zero |
| Full-time and part-time no longer separated from 2025 | 2025-2026 | Employees who are not full-time students and report no paid work under 30 hours count as full-time | Little, see robustness checks |
| "AI/ML engineer" became its own role in 2025 | 2025-2026 | Joined with data scientist, because the 2023-2024 option was "Data scientist or machine learning specialist" | No, tested by leaving them out |
| Tool questions not reached by everyone in 2025-2026 | Difference between the last two columns of the first table | Left out: a blank is "unknown", not "does not use it" | Possibly, if people who stop early differ |
| The same person may answer in several years; the survey is anonymous | Unknown | Answers are treated as independent; every year is also modelled alone | Intervals may be slightly too narrow. AWS is clear in each year alone |
| Respondents are volunteers | All | Named as a limit everywhere | Yes, for pay levels; less for gaps between similar people |

## Job ads

| Problem | Size | Treatment | Could it change a conclusion? |
| --- | --- | --- | --- |
| US ads filed under "Sudan". The country column copies the search location | {{audit_ads_overview | item=Filed under Sudan | n | int}} ads; their locations are US cities and states or remote | Moved to the United States | Yes: Sudan would look like a leading, high-paying data market |
| Pay outside the US comes mostly from one site, Ai-Jobs.net | {{audit_ads_estimated_pay | area=All other countries,estimated_pay_site=True | ads_with_yearly_pay | int}} of {{audit_ads_pay_outside_us | area=Outside the United States | yearly_pay | int}} yearly figures ({{audit_ads_pay_outside_us | area=Outside the United States | share_from_ai_jobs | share}}) | Left out everywhere, including {{audit_ads_estimated_pay | area=United States,estimated_pay_site=True | ads_with_yearly_pay | int}} US ads | Yes: it would present a website's estimates as employers' offers |
| Few ads state pay | Only {{audit_ads_pay_by_country | country=United States | share_with_pay | share1}} of US ads and under 4% elsewhere (countries with 2,000 or more ads) | Pay analysis limited to the US | Yes: ads with pay are a selected group, led by states with pay-disclosure laws |
| Repeated ads | {{audit_ads_overview | item=Repeated ads removed (data roles) | n | int}} in data roles | One copy kept per company, title, place and skill list | Little |
| No skills listed, all ads | {{audit_ads_overview | item=No skills listed | n | int}} ads | Left out of skill shares | Little |
| Remote ads without a clear place | {{audit_ads_overview | item=Location is "Anywhere" or empty | n | int}} ads | Kept in worldwide figures, left out of country figures | Little |
| US ads with an employer's yearly pay that list no skills | {{audit_ads_overview | item=Clean US ads with yearly pay; employer figure; skills listed | n | int}} of {{audit_ads_overview | item=Clean US ads with yearly pay, employer figure | n | int}} remain | The rest are left out of the pay model, because an empty list may mean that no skill was recognised | Little |
| Hourly pay | {{audit_ads_overview | item=Hourly pay stated | n | int}} ads | Left out; added at 2,080 hours a year as a check | Yes for the smaller gaps: AWS and BigQuery in ads are no longer clearly above zero, Spark is, see [ad_gap_variants.csv](../results/ad_gap_variants.csv) |

Ai-Jobs.net figures are treated as estimates for this reason. Outside the US, the ten most common values cover {{audit_ads_estimated_pay | area=All other countries,estimated_pay_site=True | share_in_10_most_common_values | share}} of its yearly pay figures, and the same amounts appear in many countries: exactly 147,500 USD is shown in {{audit_ads_repeated_values | pay_year=147500.0 | countries | int}} countries. Employers in India, Poland and Portugal do not offer identical dollar salaries. That the site calculates them is my inference; the dataset does not say so.

{{block ads_pay}}

## Demand index (Indeed)

| Check | Result |
| --- | --- |
| Gaps | None: every day from 1 February 2020 to 4 December 2026 is present in all series |
| Coverage | "Data & Analytics" for US, GB, DE, CA and AU. France only has "Software Development", so France gets no data-role forecast |
| Breaks | Largest weekly move: Australia {{audit_demand_series | country_code=AU,sector=Data & Analytics | largest_weekly_log_move | num2}} on the log scale, about a quarter, during 2020-2026; Germany {{audit_demand_series | country_code=DE,sector=Data & Analytics | largest_weekly_log_move | num2}} |
| Revisions | Compared with the file published in December 2025, past values moved by {{audit_demand_series | country_code=AU,sector=Data & Analytics | mean_revision_points | num1}} points on average in Australia, {{audit_demand_series | country_code=CA,sector=Data & Analytics | mean_revision_points | num1}} in Canada and {{audit_demand_series | country_code=US,sector=Data & Analytics | mean_revision_points | num1}} in the US |

Because of these revisions, backtests on today's revised file look slightly better than real-time forecasts would have been, most of all in Australia and Canada.

## Eurostat and World Bank

- ICT specialists' share of online ads is labelled "statistics under development", its set of job sites changes, and ICT specialists are a much wider group than data professionals. It is shown as context only.
- Official earnings are for "Professionals" in 2022, a broad group. Used only to check that country levels rank sensibly.
- Purchasing-power factors end in 2025. For 2026 they are moved forward with monthly consumer prices. Australia, New Zealand, Serbia and Ukraine have no such prices, so their 2025 factor is kept.
- 49 countries are mapped by name. Everyone else is kept as "Other countries" and has no purchasing-power figure.
