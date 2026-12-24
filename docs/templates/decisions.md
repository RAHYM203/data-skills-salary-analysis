# Decisions and reasons

The main choices in this project and the reasons for them. Where a choice could change the result, the last column says how it was tested.

| # | Decision | Reason | Tested? |
| --- | --- | --- | --- |
| 1 | Pin the survey, Indeed and job-ads files to fixed versions with checksums; store the small World Bank and Eurostat downloads in the repository | Those files change in place. Anyone who rebuilds must get the same numbers. `python -m skillpay.download --refresh` fetches new versions | Checksums at every run |
| 2 | Never combine survey pay and advertised pay | Different meaning: one is total pay of a person, the other an offer | Compared side by side |
| 3 | All pay in June 2026 US dollars | Four survey years need one price level | Year is also a control |
| 4 | Remove pay more than 8 times away from the country median | A monthly figure entered as yearly is 12 times too low; 8 catches most of them and keeps real low and high pay | Factor 4, no rule, and capping: see [findings](findings.md) |
| 5 | Pool 2023-2026 instead of using only 2026 | 2026 alone has {{audit_survey_funnel | survey_year=2026 | usable | int}} usable data professionals, too few for countries | 2026 only and 2025-2026 only |
| 6 | Put all studied skills in one model | People who use Snowflake often also use AWS. One model at a time would count the same gap twice | Each step is in [gap_ladder.csv](../results/gap_ladder.csv) |
| 7 | Control for the number of other tools listed | Long lists may mark senior or enthusiastic people | Run without it |
| 8 | Merge AI/ML engineers with data scientists | The 2023-2024 option covered both | Run without them |
| 9 | Partial pooling for country, role and experience | Splitting the data gives tiny groups with random large gaps. Pooling pulls them towards the overall gap by an amount the data decide | Country-only models shown next to it |
| 10 | Holm correction over the 22 survey skills and over the 25 ad skills | Testing many skills produces accidental findings | Corrected p-values are in the results files |
| 11 | Pay in ads: United States only, without Ai-Jobs.net | About {{audit_ads_pay_outside_us | area=Outside the United States | share_from_ai_jobs | share}} of yearly pay outside the US comes from that site and looks calculated | All countries and hourly pay added |
| 12 | Move {{audit_ads_overview | item=Filed under Sudan | n | int}} "Sudan" ads to the United States | Their locations are US places | Counted in the audit |
| 13 | Forecast only the "Data & Analytics" index; none for France | France only has "Software Development" | - |
| 14 | A model replaces "no change" only if its error is at least 5% lower, a bootstrap interval for the difference excludes zero, and it is not worse in the last 52 weeks | Prevents a complicated model that is better by luck | [forecast_backtest.csv](../results/forecast_backtest.csv) |
| 15 | Do not use official US pay statistics | The download was blocked where this project was built. The European official source is used for the check | - |
| 16 | Use the published 2025 file with {{audit_survey_funnel | survey_year=2025 | all_responses | int}} rows as it is | The file is the primary source | - |
| 17 | Report the yearly demand change from four-week averages | One week can jump: Germany fell sharply in the last week | Last week and 13-week averages are in [demand_trend.csv](../results/demand_trend.csv) |

## Dashboard rules

The dashboard suggests a skill for pay only if its gap for the chosen group is clear (interval above zero) and at least 5%, the class below is "Best supported for higher pay" or "Supported in some countries or roles", and at least 5% of ads for the chosen country and role name it. Suggested skills are ordered by demand, because their gaps cannot be told apart. Above that suggestion it shows up to three skills that employers ask for far more often: named in at least half of the ads, or in at least 25% and twice as often as the suggested skill. A skill that goes with lower pay in both sources is not suggested there, only mentioned as often asked for. The confidence shown is "medium" when US ads for the same role agree and the country's own data show the gap after correcting for the number of countries tested, and "low to medium" otherwise. It is never "high", because no source here can show cause and effect.

## Decision guide thresholds

Set in [src/skillpay/config.py](../src/skillpay/config.py) before any skill model was run.

| Threshold | Value | Reason |
| --- | --- | --- |
| Gap worth acting on | 5% | Below this, normal differences between employers matter more |
| "No large pay advantage" | whole interval below +10%, in both sources | Rules out a large gap, instead of only failing to find one |
| Useful demand | named in 5% of ads | One ad in twenty |
| Common requirement | named in 15% of ads | About one ad in seven |

Classes, checked in this order:

1. **Best supported for higher pay**: survey gap at least 5% and clear after correction, confirmed by US ads, and named in at least 5% of ads.
2. **Not enough evidence**: the two sources point in opposite directions, both clearly.
3. **Supported in some countries or roles**: survey gap at least 5% and clear overall, and in at least one country with enough data the pooled gap is clear and 5% of ads name the skill.
4. **No large pay advantage**: the whole interval is below +10% in every source. This includes skills that go with lower pay. Split into **common requirement** (15% of ads or more) and **less often required**.
5. **Not enough evidence**: everything else.

### Changes made after seeing results

These choices were not fixed in advance, so they are listed separately.

- The first plan had four classes. Several skills had little pay difference and low demand, which fitted none of them, so the fourth class was split in two. No threshold was moved.
- The forecast rule got its third condition (not worse than "no change" in the last 52 weeks) because the first version published a model for the United States whose advantage came only from 2022-2023, and a model for Germany that had recently become worse.
- The yearly change in demand is now judged by fixed limits (5% and 10%) on four-week averages. The first version compared a single week with the size of 12-week moves.
- Two class names were changed for clarity ("Learn first" became "Best supported for higher pay", "little pay difference" became "no large pay advantage"). No skill moved because of the names.
- Pay tables now show employees only, and "Databricks" in the 2024 list of platforms is counted together with "Databricks SQL".

### Limit of the "confirmed" rule

"Confirmed" asks each source for a 95% interval, not for a corrected one. In ads, AWS, Snowflake and BigQuery pass only the first test. Requiring the stricter test in both sources would leave Spark alone in the first class.
