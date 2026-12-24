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

Fixed in [config.py](../src/skillpay/config.py) and not moved after seeing results.

| Threshold | Value | Reason |
| --- | --- | --- |
| Gap worth acting on | 5% | Below this, normal differences between employers matter more |
| "No large pay advantage" | whole interval below +10% in every source | Rules out a large gap instead of only failing to find one |
| Useful demand | 5% of ads | One ad in twenty |
| Common requirement | 15% of ads | About one ad in seven |

The classes, checked in this order:

1. **Best supported for higher pay.** Survey gap of at least 5% that survives the correction for many skills, a clear gap in US ads, and named in at least 5% of ads.
2. **Not enough evidence.** The two sources clearly disagree.
3. **Supported in some countries or roles.** Survey gap of at least 5%, clear overall and in at least one country where 5% of ads name the skill.
4. **No large pay advantage.** The whole interval is below +10% everywhere, which includes skills with lower pay. Split by demand into "common requirement" and "less often required".
5. **Not enough evidence.** Everything else.

"A clear gap in US ads" means a 95% interval above zero, without the correction for 25 skills. With the correction, Spark alone would be in the first class.

## Changed after seeing results

These choices were not fixed in advance, so they are listed separately.

- The first plan had four classes. Several skills had little pay difference and low demand, so one class was split in two. No threshold moved.
- The forecast rule changed twice. The first two versions chose and judged models on the same dates and published a model for Germany. Separating the two periods removed it. The German forecast for mid-February went from 64.5 to {{forecast | country=DE,horizon=12 | forecast | num1}}.
- The pooled model first assumed that pay is equally noisy in every country. It is not, so each country now has its own noise level. AWS estimates moved by up to 1.3 percentage points, and all 12 countries stayed above zero.
- Pay tables now show employees only.
- The advice per role first used the overall class of a tool. It now also needs a clear gap among people in that role. This removed Spark for data scientists and AWS for analysts from the dashboard and the examples ([role_advice.csv](../results/role_advice.csv)).

## Dashboard rules

The dashboard suggests a skill for pay if its gap in the chosen group is clear and at least 5%, its class is one of the two "supported" ones, people in the chosen role show a clear gap on their own answers after correction, and at least 5% of ads for that country and role name it. Demand sets the order, because the gaps cannot be told apart. If ads ask far more often for something the user lacks (half of all ads, or a quarter and twice as often), that comes first. Skills with lower pay in both sources are never suggested.

Confidence is "medium" when US ads for the same role agree and the country's own answers show the gap after correction. Otherwise it is "low to medium". It is never "high", because no source here separates cause from effect.
