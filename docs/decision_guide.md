# Decision guide

Read the four steps, then find your group in the table. For your own country, role and experience use the [dashboard](index.html).

1. If you are missing a common requirement for your role, learn that first. That means SQL and Python for everyone, and Excel, Tableau or Power BI for analysts. The survey shows no clear pay gap for SQL and Python, but US analyst ads that name them offer 5% and 6% more.
2. If you have the basics, choose from AWS, Spark and Snowflake. Their pay gaps cannot be told apart, so take the one that ads in your country and role name most often.
3. If you are an analyst, check the demand first. For analysts alone, the survey shows no clear gap for AWS (+6%, -3.7% to +16.6%), nor for Spark, so those figures lean on scientists and engineers. Snowflake (+17%, +3.8% to +31.1%) and BigQuery (+22%, +7.8% to +38.6%) are clear, but rest on only 89 and 101 users. In France, Italy, the Netherlands and the United Kingdom, none of the three reaches 5% of analyst ads (AWS in France: 4.8%). There, these skills mainly make sense if you want to move towards data engineering.
4. If your country is not listed, the survey has fewer than 100 data professionals there. Use the all-countries figure with extra care.

## All 25 skills

"Adjusted gap" compares people (or ads) that are similar in country, role, experience and other skills. It is not the pay rise you would get from learning the skill. The rules behind the groups are in [decisions.md](decisions.md#decision-guide-thresholds).

### Best supported for higher pay

| Skill | Survey: adjusted gap (95% interval) | Survey users | US job ads: adjusted gap | Asked for in ads | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| AWS | +11% (+7% to +14%) | 2,350 of 5,101 | +2% (0% to +5%) | 21% | Two sources agree |
| Apache Spark | +10% (+6% to +15%) | 889 of 3,412 | +3% (+1% to +5%) | 20% | Two sources agree |
| Snowflake | +10% (+6% to +14%) | 704 of 5,101 | +2% (0% to +4%) | 9% | Two sources agree |

### Supported in some countries or roles

| Skill | Survey: adjusted gap (95% interval) | Survey users | US job ads: adjusted gap | Asked for in ads | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Kubernetes | +9% (+5% to +13%) | 1,089 of 5,101 | +3% (0% to +7%) | 5% | Clear in one source only |
| BigQuery | +9% (+4% to +14%) | 870 of 5,101 | +4% (+1% to +7%) | 4% | Two sources agree |

### Common requirement, no large pay advantage

| Skill | Survey: adjusted gap (95% interval) | Survey users | US job ads: adjusted gap | Asked for in ads | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Microsoft Azure | -1% (-4% to +2%) | 1,465 of 5,101 | 0% (-2% to +1%) | 20% | No clear gap in either source |
| SQL | -2% (-5% to +2%) | 3,629 of 5,101 | +2% (0% to +4%) | 59% | Clear in one source only |
| Python | -4% (-8% to +1%) | 4,444 of 5,101 | +6% (+5% to +8%) | 58% | Clear in one source only |
| R | -7% (-10% to -4%) | 1,054 of 5,101 | -3% (-5% to -2%) | 20% | Two sources agree |
| Excel | not asked | - | -8% (-10% to -7%) | 20% | One source (US job ads) |
| Tableau | not asked | - | +1% (-1% to +2%) | 20% | One source (US job ads) |
| Power BI | not asked | - | -2% (-3% to 0%) | 16% | One source (US job ads) |

### No large pay advantage, less often required

| Skill | Survey: adjusted gap (95% interval) | Survey users | US job ads: adjusted gap | Asked for in ads | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Hadoop | +3% (-3% to +10%) | 376 of 3,412 | +1% (-2% to +3%) | 10% | No clear gap in either source |
| Bash / shell | +1% (-2% to +4%) | 2,218 of 5,101 | +2% (-2% to +6%) | 4% | No clear gap in either source |
| PostgreSQL | +1% (-2% to +4%) | 2,488 of 5,101 | -2% (-6% to +1%) | 3% | No clear gap in either source |
| scikit-learn | +1% (-3% to +6%) | 1,376 of 3,412 | -2% (-6% to +1%) | 3% | No clear gap in either source |
| Docker | +1% (-2% to +5%) | 2,697 of 5,101 | -3% (-6% to 0%) | 5% | Clear in one source only |
| Java | +1% (-3% to +5%) | 936 of 5,101 | +1% (-1% to +4%) | 12% | No clear gap in either source |
| Google Cloud | 0% (-3% to +4%) | 1,385 of 5,101 | -2% (-5% to +1%) | 7% | No clear gap in either source |
| JavaScript / TypeScript | -1% (-4% to +2%) | 1,954 of 5,101 | -3% (-6% to 0%) | 3% | Clear in one source only |
| pandas / NumPy | -2% (-6% to +3%) | 2,333 of 3,412 | +1% (-2% to +4%) | 5% | No clear gap in either source |
| PyTorch / TensorFlow / Keras | -4% (-8% to +1%) | 1,258 of 3,412 | +3% (+1% to +6%) | 6% | Clear in one source only |
| Microsoft SQL Server | -4% (-7% to -1%) | 1,598 of 5,101 | -2% (-4% to 0%) | 6% | Clear in one source only |
| MySQL / MariaDB | -8% (-11% to -5%) | 1,598 of 5,101 | -2% (-5% to +2%) | 4% | Clear in one source only |

### Not enough evidence

| Skill | Survey: adjusted gap (95% interval) | Survey users | US job ads: adjusted gap | Asked for in ads | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Databricks | +8% (+3% to +14%) | 500 of 2,842 | -3% (-5% to 0%) | 8% | Sources disagree |

BigQuery is confirmed in both sources but is named in under 5% of ads in most countries. Kubernetes is clear in the survey, not in ads. R goes with lower pay in both sources, but it is still a common requirement.

## By country

The AWS gap, demand and trend for each of the 12 countries are in the [README](../README.md#by-country).

## Three worked examples

### Junior analyst in Poland

Already knows Excel, SQL. Typical pay is a median of 54k USD a year (51k to 66k), based on 85 data professionals of all levels.

- Most requested in ads, beyond what they know: Python (33%), Tableau (26%), Power BI (25%), R (11%).
- Learn first: Python, Tableau, Power BI. Ads ask for them far more often than for AWS.
- Consider later, for pay: AWS. Users earn 11% more than similar people (95% interval +2% to +22%), and 7% of analyst ads in the country name it.

The estimate rests on 50 AWS users among 117 data professionals in the country. Only 4 match country, role and experience at once, so it leans on other countries and groups. Almost none of the 50 Polish AWS users are junior analysts, and on Polish data alone the result is not clear. Few analyst ads in Poland name AWS, and AWS shows no clear gap in US analyst ads. Python may open more doors: it is in a third of Polish analyst ads, and US analyst ads that name it offer about 6% more. The gap may also reflect stronger candidates rather than the tool.

### Data engineer in Germany, 7 years

Already knows Python, SQL, Docker. Typical pay is a median of 89k USD a year (82k to 94k), based on 45 data engineers with 5-9 years.

- Most requested in ads, beyond what they know: Microsoft Azure (36%), AWS (32%), Apache Spark (30%), Java (23%).
- Next, for pay: AWS. Users earn 10% more than similar people (95% interval +2% to +17%), and 32% of data engineer ads in the country name it.
- Also supported: Apache Spark (+11%, in 30% of ads), Snowflake (+12%, in 13% of ads), BigQuery (+10%, in 6% of ads). These gaps cannot be told apart, so the order follows demand.

The estimate rests on 149 AWS users among 387 data professionals in the country. Only 48 match country, role and experience at once, so it leans on other countries and groups. US data engineer ads show no clear gap for AWS alone (+1%, -1.2% to +4.1%), so the evidence rests on the survey. German demand for data roles is falling, so timing and job security may matter more than a skill. The Spark figure is from 2023-2024. If your employer uses Azure, which German engineer ads name most, AWS may be less useful than these averages suggest.

### Senior data scientist in the United States

Already knows Python, SQL, R, pandas, scikit-learn. Typical pay is a median of 197k USD a year (183k to 207k), based on 246 data scientists with 10+ years.

- Most requested in ads, beyond what they know: Tableau (26%), Apache Spark (23%), AWS (20%), PyTorch / TensorFlow / Keras (17%).
- Next, for pay: Apache Spark. Users earn 9% more than similar people (95% interval +2% to +17%), and 23% of data scientist ads in the country name it.
- Also supported: AWS (+10%, in 20% of ads), Snowflake (+10%, in 5% of ads). These gaps cannot be told apart, so the order follows demand.

The estimate rests on 223 Apache Spark users among 931 data professionals in the country. Only 156 match country, role and experience at once, so it leans on other countries and groups. At this level pay depends on employer and on shares, which the survey does not separate. US ads show a much smaller Spark gap (about 3%). The Spark figure is from 2023-2024.

## For hiring managers

Set the range by role, experience and country first, and treat a single tool as an adjustment of a few percent at most. Ranges in US dollars and local currency are in [pay_ranges.md](pay_ranges.md).

