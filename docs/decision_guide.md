# Decision guide

Three steps, then the evidence for all 25 skills. For your own country and experience, use the [dashboard](index.html).

1. **Cover the basics of your role first.** That is SQL and Python for everyone, plus Excel, Tableau or Power BI for analysts. US analyst ads that name Excel offer 8% less than similar ads, so treat it as a way to qualify, not to earn more. US analyst ads that name SQL or Python offer 5% and 6% more, but the survey shows no clear gap for either.
2. **Then pick a tool that is common in your role and goes with higher pay.** Engineers: AWS or Spark, then Snowflake. Data scientists and ML engineers: AWS or Spark. Analysts: no such tool.
3. **Let local ads break the tie.** The pay gaps of these tools cannot be told apart. If your employer or region runs on Azure, that may matter more than any of these averages.

No country listed for you? Fewer than 100 data professionals answered there. Use the all-countries figure with extra care.

## Which tool for which role?

A tool gets a "yes" if it goes with higher pay in both the survey and US ads, for all data roles together, and at least 15% of ads for the role name it. The dashboard and the examples below apply the same rule to the ads of your country. Each cell also shows the two pay gaps inside that role alone.

| Tool | Data engineer | Data scientist / ML | Data analyst |
| --- | --- | --- | --- |
| AWS | **Yes.** In 38% of ads<br>Survey +12% (+7% to +18%)<br>US ads +1% (-1% to +4%) | **Yes.** In 20% of ads<br>Survey +11% (+6% to +16%)<br>US ads +4% (+1% to +7%) | No. In 6% of ads<br>Survey +6% (-4% to +17%)<br>US ads +2% (-2% to +6%) |
| Apache Spark | **Yes.** In 38% of ads<br>Survey +13% (+7% to +20%)<br>US ads +2% (0% to +5%) | **Yes.** In 21% of ads<br>Survey +6% (-1% to +14%)<br>US ads +4% (+1% to +7%) | No. In 4% of ads<br>Survey 0% (-20% to +26%)<br>US ads +7% (+1% to +13%) |
| Snowflake | **Yes.** In 17% of ads<br>Survey +6% (+1% to +11%)<br>US ads +3% (+1% to +5%) | No. In 4% of ads<br>Survey +12% (+5% to +20%)<br>US ads 0% (-4% to +3%) | No. In 4% of ads<br>Survey +17% (+4% to +31%)<br>US ads +3% (0% to +7%) |
| BigQuery | No. In 6% of ads<br>Survey +3% (-4% to +10%)<br>US ads 0% (-4% to +3%) | No. In 2% of ads<br>Survey +9% (+2% to +17%)<br>US ads +10% (+3% to +18%) | No. In 2% of ads<br>Survey +22% (+8% to +39%)<br>US ads +8% (+1% to +15%) |
| Kubernetes | No. In 9% of ads<br>Survey +6% (+1% to +12%)<br>US ads +5% (0% to +9%) | No. In 4% of ads<br>Survey +12% (+6% to +18%)<br>US ads +2% (-3% to +8%) | No. In 1% of ads<br>Survey +8% (-9% to +29%)<br>US ads -8% (-20% to +6%) |

Demand decides here, because the gaps do not clearly differ between roles. Of 15 comparisons one stands out before correction, BigQuery for analysts against engineers, and none after it ([role_differences.csv](../results/role_differences.csv)). BigQuery for analysts rests on 101 people.

Some of the "yes" cells are weak on their own: AWS and Spark are not clear in engineer ads, and Spark is not clear among scientists in the survey. That is why AWS comes first for scientists, although ads name both about equally often.

### What if the 15% rule were different?

The cut-off is a judgement, so here is the advice under five of them:

| Named in at least | Data engineer | Data scientist / ML | Data analyst |
| --- | --- | --- | --- |
| 5% | AWS, Apache Spark, Snowflake, BigQuery | AWS, Apache Spark | AWS |
| 10% | AWS, Apache Spark, Snowflake | AWS, Apache Spark | none |
| **15% (used here)** | AWS, Apache Spark, Snowflake | AWS, Apache Spark | none |
| 20% | AWS, Apache Spark | Apache Spark | none |
| 25% | AWS, Apache Spark | none | none |

## Three worked examples

### Junior analyst in Poland

Knows Excel, SQL. Median pay is 54k USD a year (51k to 66k, from 85 data professionals of all levels).

- **Next Python, Tableau or Power BI.** Analyst ads in the country ask for them most: Python (33%), Tableau (26%), Power BI (25%), R (11%).
- **No tool to learn for pay alone.** No tool with higher pay in both sources is named in 15% of these ads.

AWS users in Poland earn 12% more than similar people (+5% to +21%), but only 7% of Polish analyst ads name AWS and almost none of its users there are junior analysts. Python is the best documented step: US analyst ads that name it offer 6% more.

### Data engineer in Germany, 7 years

Knows Python, SQL, Docker. Median pay is 89k USD a year (82k to 94k, from 45 data engineers with 5-9 years).

- **Next AWS or Apache Spark.** Pay gap among similar people and share of data engineer ads in the country: AWS +9% (+3% to +16%), named in 32%; Apache Spark +10% (+2% to +19%), named in 30%.
- Most requested beyond what they know: Microsoft Azure (36%), AWS (32%), Apache Spark (30%), Java (23%).

The AWS figure rests on 149 users among 387 data professionals in the country. 48 of those 387 match role and experience as well, so it leans on other groups. US engineer ads show no clear gap for either tool (AWS +1%, Spark +2%), so this rests on the survey. Germany advertises fewer data jobs than a year ago, so timing may matter more than a skill, and German engineer ads name Azure even more often than AWS.

### Senior data scientist in the United States

Knows Python, SQL, R, pandas, scikit-learn. Median pay is 197k USD a year (183k to 207k, from 246 data scientists with 10+ years).

- **Next AWS or Apache Spark.** Pay gap among similar people and share of data scientist ads in the country: AWS +11% (+6% to +16%), named in 20%; Apache Spark +9% (+2% to +16%), named in 23%.
- Most requested beyond what they know: Tableau (26%), Apache Spark (23%), AWS (20%), PyTorch / TensorFlow / Keras (17%).

The AWS figure rests on 746 users among 1,389 data professionals in the country. 277 of those 1,389 match role and experience as well, so it leans on other groups. At this level pay depends on the employer and on shares, which the survey does not separate. US data scientist ads show smaller gaps for both tools (AWS +4%, Spark +4%). In the survey scientists alone are clear for AWS (+6% to +16%) but not for Spark (-1% to +14%), so AWS comes first.

## All 25 skills

The gap compares people, or ads, that are similar in country, role, experience and other skills. It is not the raise you would get. The rules for the groups are in [decisions](decisions.md#decision-guide-thresholds).

**Best supported for higher pay**

| Skill | Survey gap (95% interval) | Users | US ads gap (95% interval) | In data-job ads |
| --- | ---: | ---: | ---: | ---: |
| AWS | +11% (+7% to +14%) | 2,350 of 5,101 | +2.3% (+0.2% to +4.5%) | 21% |
| Apache Spark | +10% (+6% to +15%) | 889 of 3,412 | +3.3% (+1.3% to +5.2%) | 20% |
| Snowflake | +10% (+6% to +14%) | 704 of 5,101 | +2.0% (+0.3% to +3.7%) | 9% |

**Supported in some countries or roles**

| Skill | Survey gap (95% interval) | Users | US ads gap (95% interval) | In data-job ads |
| --- | ---: | ---: | ---: | ---: |
| Kubernetes | +9% (+5% to +13%) | 1,089 of 5,101 | +3.3% (-0.1% to +6.9%) | 5% |
| BigQuery | +9% (+4% to +14%) | 870 of 5,101 | +4.0% (+0.7% to +7.3%) | 4% |

**Common requirement, no large pay advantage**

| Skill | Survey gap (95% interval) | Users | US ads gap (95% interval) | In data-job ads |
| --- | ---: | ---: | ---: | ---: |
| Microsoft Azure | -1% (-4% to +2%) | 1,465 of 5,101 | -0.4% (-1.9% to +1.1%) | 20% |
| SQL | -2% (-5% to +2%) | 3,629 of 5,101 | +2.0% (+0.3% to +3.7%) | 59% |
| Python | -4% (-8% to +1%) | 4,444 of 5,101 | +6.4% (+4.7% to +8.0%) | 58% |
| R | -7% (-10% to -4%) | 1,054 of 5,101 | -3.4% (-5.1% to -1.7%) | 20% |
| Excel | not asked | - | -8.4% (-10.0% to -6.7%) | 20% |
| Tableau | not asked | - | +0.7% (-0.8% to +2.3%) | 20% |
| Power BI | not asked | - | -1.8% (-3.4% to 0.0%) | 16% |

**No large pay advantage, less often required**

| Skill | Survey gap (95% interval) | Users | US ads gap (95% interval) | In data-job ads |
| --- | ---: | ---: | ---: | ---: |
| Hadoop | +3% (-3% to +10%) | 376 of 3,412 | +0.8% (-1.5% to +3.1%) | 10% |
| Bash / shell | +1% (-2% to +4%) | 2,218 of 5,101 | +2.1% (-1.8% to +6.2%) | 4% |
| PostgreSQL | +1% (-2% to +4%) | 2,488 of 5,101 | -2.5% (-5.6% to +0.8%) | 3% |
| scikit-learn | +1% (-3% to +6%) | 1,376 of 3,412 | -2.4% (-5.7% to +1.1%) | 3% |
| Docker | +1% (-2% to +5%) | 2,697 of 5,101 | -3.4% (-6.4% to -0.2%) | 5% |
| Java | +1% (-3% to +5%) | 936 of 5,101 | +1.5% (-0.6% to +3.6%) | 12% |
| Google Cloud | 0% (-3% to +4%) | 1,385 of 5,101 | -2.0% (-4.8% to +0.9%) | 7% |
| JavaScript / TypeScript | -1% (-4% to +2%) | 1,954 of 5,101 | -3.0% (-5.8% to -0.2%) | 3% |
| pandas / NumPy | -2% (-6% to +3%) | 2,333 of 3,412 | +0.7% (-2.3% to +3.9%) | 5% |
| PyTorch / TensorFlow / Keras | -4% (-8% to +1%) | 1,258 of 3,412 | +3.4% (+1.0% to +5.9%) | 6% |
| Microsoft SQL Server | -4% (-7% to -1%) | 1,598 of 5,101 | -2.1% (-4.3% to +0.2%) | 6% |
| MySQL / MariaDB | -8% (-11% to -5%) | 1,598 of 5,101 | -1.8% (-5.3% to +1.8%) | 4% |

**No clear answer on pay**

| Skill | Survey gap (95% interval) | Users | US ads gap (95% interval) | In data-job ads |
| --- | ---: | ---: | ---: | ---: |
| Databricks | +8% (+3% to +14%) | 500 of 2,842 | -2.8% (-5.4% to -0.2%) | 8% |

Databricks has no clear answer because the survey and the ads contradict each other. Python is the second most requested skill; US ads show a gap for it, the survey does not. BigQuery is clear in both sources, but few ads name it. Kubernetes is clear in the survey and not in ads. R goes with lower pay in both, yet it is still a common requirement for data scientists.

