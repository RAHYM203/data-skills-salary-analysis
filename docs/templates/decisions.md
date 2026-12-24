# Decisions and reasons

Choices that could reasonably have gone another way, and how each was tested.

| Decision | Reason | How it was tested |
| --- | --- | --- |
| Pool 2023-2026 instead of using 2026 alone | 2026 has {{audit_survey_funnel | survey_year=2026 | usable | int}} usable data professionals, too few for countries | Each year alone, and 2025-2026 |
| Put all studied skills in one model | People who use Snowflake often use AWS as well. One model per skill would count the same gap twice | [gap_ladder.csv](../results/gap_ladder.csv) shows each step |
| Control for the number of other tools | A long list may mark a senior or enthusiastic person | Run without it |
| Remove pay more than 8 times away from the country median | A monthly figure entered as yearly is 12 times too low. A factor of 8 catches most of these and keeps real extremes | Factor 4, no rule, and capping |
| Merge AI/ML engineers with data scientists | The 2023-2024 answer option covered both | Run without them |
| Partial pooling for country, role and experience | Small groups alone give random large gaps | Country-only models are shown beside it |
| Correct for testing many skills (Holm) | 22 tests produce accidental findings | Corrected values are in the results files |
| Never combine survey pay and advertised pay | One is a person's total pay, the other an offer | Shown side by side |
| Use advertised pay only from US employers | About {{audit_ads_pay_outside_us | area=Outside the United States | share_from_ai_jobs | share}} of yearly pay elsewhere comes from one site and looks calculated | All countries and hourly pay added |
| Treat "Sudan" ads as US ads | {{audit_ads_overview | item=Filed under Sudan, moved to United States | n | int}} of them. {{audit_ads_place_check | filed_under=Sudan | names_us_place | int}} name a US place, none names Sudan, and the other {{audit_ads_place_check | filed_under=Sudan | names_no_place | int}} name no place | No other country has this fault ([audit_ads_place_check.csv](../results/audit_ads_place_check.csv)). Without the ads that name no place, the AWS gap in US ads is {{ad_gap_variants | variant=US; without ads filed under Sudan that name no place,skill_id=aws | gap | pct1}} instead of {{ad_skill_gaps | skill_id=aws | gap | pct1}} |
| Publish a forecast model only if it wins on later data | The winner on past dates is flattered by the choice itself | [forecast_backtest.csv](../results/forecast_backtest.csv) |
| Judge the yearly change in demand on four-week averages | One week can jump: Germany fell sharply in the last one | Last week and 13-week averages in [demand_trend.csv](../results/demand_trend.csv) |
| Pin source files with checksums, and store the small World Bank and Eurostat extracts | Those files change in place, and a rebuild must give the same numbers | Checked at every run |

Two things were left out. Official US pay statistics could not be downloaded where this was built, so Eurostat earnings are the only outside check on pay levels. France has no data-job index at Indeed, so it has no forecast.

## Decision guide thresholds

Set in [config.py](../src/skillpay/config.py).

| Threshold | Value | Reason |
| --- | --- | --- |
| Gap worth acting on | 5% | Below this, normal differences between employers matter more |
| "No large pay advantage" | whole interval below +10% in every source | Rules out a large gap instead of only failing to find one |
| Useful demand, for the classes below | 5% of ads | One ad in twenty |
| Common requirement, also for advice per role | 15% of ads | About one ad in seven. The advice under other cut-offs is in the [decision guide](decision_guide.md#what-if-the-15-rule-were-different) |

The classes, checked in this order:

1. **Best supported for higher pay.** Survey gap of at least 5% that survives the correction for many skills, a clear gap in US ads, and named in at least 5% of ads.
2. **No clear answer on pay.** The two sources disagree: both are clear in opposite directions, or US respondents and US ads point in opposite directions and differ by more than chance after correcting for 22 skills.
3. **Supported in some countries or roles.** Survey gap of at least 5%, clear overall and in at least one country where 5% of ads name the skill.
4. **No large pay advantage.** The whole interval is below +10% everywhere, which includes skills with lower pay. Split by demand into "common requirement" and "less often required".
5. **No clear answer on pay.** Everything else.

"A clear gap in US ads" means a 95% interval above zero, without the correction for 25 skills. With the correction, Spark alone would be in the first class.

## Changed after seeing results

These choices were not fixed in advance, so they are listed separately.

- The first plan had four classes. Several skills had little pay difference and low demand, so one class was split in two.
- The forecast rule changed twice. The first two versions chose and judged models on the same dates and published a model for Germany. Separating the two periods removed it. The German forecast for mid-February went from 64.5 to {{forecast | country=DE,horizon=12 | forecast | num1}}.
- The pooled model first assumed that pay is equally noisy in every country. It is not, so each country now has its own noise level. AWS estimates moved by up to 1.3 percentage points, and all 12 countries stayed above zero.
- Pay tables now show employees only.
- The advice per role first accepted tools that 5% of ads name, and in one version asked for a clear gap inside the role. The first suggested AWS to analysts on 6% of ads. The second read "clear for engineers, not clear for analysts" as a difference between roles, which the data does not show. The rule now is higher pay in both sources and 15% of ads for the role ([role_advice.csv](../results/role_advice.csv)).
- Python moved to "no clear answer" for one version and back. The first test set respondents from all countries against US ads and called the two sources contradictory. With US respondents on both sides the difference is not clear, so the class is "common requirement, no large pay advantage" again.
- For data scientists AWS now comes before Spark. Ads name both about equally often, and only AWS is clear among scientists in the survey.

## Dashboard rules

The dashboard suggests a skill for pay if its gap in the chosen group is clear and at least 5%, both sources show higher pay for all data roles together, and at least 15% of ads for that country and role name it. Demand sets the order, because the gaps cannot be told apart. Among tools within five percentage points of the most requested one, those with a clear gap in the role come first. If ads ask far more often for something the user lacks (half of all ads, or a quarter and twice as often), that comes first. Skills with lower pay in both sources are never suggested.

Tools named within five percentage points of each other are suggested together.

Confidence is "medium" when US ads for the role, the role's own answers and the country's own answers all show the gap. Otherwise it is "low to medium". It is never "high", because no source here separates cause from effect.
