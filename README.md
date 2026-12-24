# Which data skill goes with higher pay?

If you work in data and can learn one new skill this year, which one is associated with the largest pay difference for someone like you? In which countries does that hold, and is demand there growing or shrinking?

The best-supported choices are **AWS, Apache Spark and Snowflake**. Data professionals who use one of them earn about 10% more than similar people who do not. US job ads show only 2% to 3% more, so treat 10% as the optimistic figure. The data cannot rank the three; pick the one that ads in your country and role ask for. Analysts who lack SQL or Python should start with those.

These are average differences between groups of people, not the effect of learning a skill.

| Skill | Raw pay gap | Gap between similar people (95% interval) | Gap in US job ads (95% interval) |
| --- | ---: | ---: | ---: |
| AWS | +30% | +11% (+7.5% to +14.3%) | +2% (+0.2% to +4.5%) |
| Apache Spark (asked 2023-2024) | +16% | +10% (+5.9% to +14.9%) | +3% (+1.3% to +5.2%) |
| Snowflake | +45% | +10% (+5.9% to +14.2%) | +2% (+0.3% to +3.7%) |

![Raw and adjusted pay differences for 22 skills. The largest raw gaps shrink sharply after adjustment.](docs/img/raw_vs_adjusted.png)

![The dashboard for a data engineer in Germany with 5 to 9 years of experience](docs/img/dashboard.png)

The picture shows the [dashboard](docs/index.html), where you can look up your own country, role and experience. GitHub only shows its source code, so download the repository and open `docs/index.html` in a browser. The [one-page memo](docs/executive_memo.md) ([PDF](docs/executive_memo.pdf)) has the recommendation, the [decision guide](docs/decision_guide.md) covers all 25 skills, and [findings](docs/findings.md) has the full evidence. Hiring managers may want the [pay ranges](docs/pay_ranges.md).

## Main findings

1. Large raw gaps mostly reflect who uses a skill: their country, role, experience and other tools. Snowflake users earn 45% more in a raw comparison, but 10% more after adjusting for country, role, experience, company size and other skills. The sample is 5,101 answers from data professionals (3,412 for Spark).
2. The three leading skills and BigQuery point the same way in a second source, 13,903 US job ads, with smaller gaps (BigQuery +4%, +0.7% to +7.3%). The ad evidence is fragile. Only Spark passes a strict correction for testing many skills, and only AWS stays clear when ads of the same company are compared. R goes with lower pay in both sources.
3. The most requested skills are not the ones with the pay gap. SQL is in 59% of 2023 data-job ads and Python in 58%, yet neither shows a clear pay difference in the survey. US ads disagree in part: there Python goes with 6% higher pay (+4.7% to +8.0%) and SQL with 2% (+0.3% to +3.7%).
4. Analysts should look at SQL and Python before cloud tools. In 4,707 US analyst ads the two go with 5% (+2.8% to +7.6%) and 6% (+3.8% to +9.2%) higher pay. Among analysts alone the survey shows no clear AWS gap (+6%, -3.7% to +16.6%), and only 6% of analyst ads worldwide name AWS, against 38% of data engineer ads. The analyst gap is clear for Snowflake (+17%, +3.8% to +31.1%) and BigQuery (+22%, +7.8% to +38.6%), but those figures rest on 89 and 101 users, and few analyst ads name either tool.
5. Fewer data jobs are advertised than a year ago in Germany (-17%) and slightly fewer in the United Kingdom (-9%); the United States is about the same (+4%). A 12-week forecast beat a simple "no change" guess only in Germany, where it points slightly further down. For the other four countries the published forecast is "no change".

The two sources disagree on Databricks, so it is marked "not enough evidence". Excel, Power BI and Tableau are not in the survey, so only the US ads say anything about them.

## By country

The table uses AWS because it has the most data. Each country's gap is estimated with help from the other countries; the fourth column says whether the country's own answers are enough. For the other skills see [findings](docs/findings.md#4-the-gap-looks-similar-across-countries-but-few-can-show-it-alone).

| Country | AWS pay gap (95% interval) | AWS users | Clear on this country's data alone? | AWS in 2023 ads: analysts / engineers | Data jobs advertised, against a year ago |
| --- | ---: | ---: | ---: | ---: | ---: |
| United States | +10% (+5% to +15%) | 746 of 1,389 | yes | 6% / 46% | about the same (+4%) |
| United Kingdom | +13% (+6% to +20%) | 197 of 404 | weakly | 4% / 38% | slightly lower (-9%) |
| Germany | +9% (+2% to +16%) | 149 of 387 | weakly | 5% / 32% | lower (-17%) |
| France | +10% (+2% to +18%) | 95 of 250 | no | 5% / 31% | no index |
| India | +10% (+2% to +18%) | 116 of 225 | no | 9% / 40% | no index |
| Canada | +10% (+2% to +18%) | 80 of 175 | no | 6% / 37% | slightly lower (-6%) |
| Spain | +12% (+4% to +21%) | 79 of 152 | no | 8% / 39% | no index |
| Brazil | +11% (+3% to +20%) | 65 of 149 | no | 17% / 43% | no index |
| Australia | +9% (+1% to +17%) | 68 of 145 | no | 10% / 42% | lower (-18%) |
| Netherlands | +9% (+1% to +17%) | 53 of 135 | no | 4% / 24% | no index |
| Poland | +14% (+5% to +23%) | 50 of 117 | no | 7% / 37% | no index |
| Italy | +9% (+1% to +18%) | 43 of 103 | no | 4% / 33% | no index |

"Weakly" means that the interval is above zero, but not after correcting for testing 12 countries. "No index" means Indeed publishes no data-job index for that country. The last column compares the four weeks to 29 November 2026 with the same weeks a year earlier; under 5% counts as "about the same" and 5% to 10% as "slightly".

## Two problems in the job-ads data

The job-ads dataset is popular, and two of its quirks would have changed the results. It files 21,781 US ads under "Sudan". And 86% of its yearly pay figures outside the US come from one website and look like that site's own estimates, not employers' offers. Both are described in [data quality](docs/data_quality.md), along with what was left out and why.

## Method

| Step | What | Where |
| --- | --- | --- |
| Clean and join | Four survey years, 785,741 job ads, price and exchange data, in DuckDB SQL | [sql/](sql) |
| Choose skills | 25 skills by how common they are, before looking at pay | [sql/08_skill_selection.sql](sql/08_skill_selection.sql) |
| Adjust | Regression on the logarithm of pay with robust errors and a correction for testing many skills | [src/skillpay/models.py](src/skillpay/models.py) |
| Countries, roles, experience | Partial pooling, which pulls small groups towards the overall result | [src/skillpay/stats.py](src/skillpay/stats.py) |
| Second source | The same skills in US ads with an employer's pay figure; never averaged with the survey | [src/skillpay/models.py](src/skillpay/models.py) |
| Forecast | Four models, rolling backtests, 12 weeks ahead | [src/skillpay/forecast.py](src/skillpay/forecast.py) |

[method.md](docs/method.md) has the details, [findings.md](docs/findings.md#robustness-checks) the robustness checks, [metrics.md](docs/metrics.md) the definitions, and [decisions.md](docs/decisions.md) the choices and the reasons for them.

## Limits

- Survey respondents are volunteers from Stack Overflow, not a random sample. The survey is anonymous, so some people may appear in more than one year. 2,259 of the 5,101 usable answers are from 2023.
- The survey records use of a tool, not how well someone knows it. Ability, employer quality and city are not recorded and may explain part of the gaps. Industry and management role are recorded for some people; adding them changes little ([method](docs/method.md)).
- Spark was only asked about in 2023 and 2024. Whether its gap still holds in 2026 is unknown.
- Job ads give usable pay only for the United States in 2023. Skill demand is also from 2023 and may have changed.
- The demand index covers the whole occupation in five countries, not single skills.

## Rebuild it

You need Python 3.12 or newer and about 2 GB of disk space. No account or key is required.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

`run_all.py` downloads the pinned files, checks their checksums, builds the database, runs the tests and models, and rewrites the charts, documents and dashboard data. The estimates, intervals and sample sizes in the documents are filled in from [results/](results) by [src/skillpay/render.py](src/skillpay/render.py).

## Data and licences

Stack Overflow Developer Survey 2023-2026 (ODbL 1.0) · Data jobs dataset by Luke Barousse (Apache-2.0) · Indeed Hiring Lab Job Postings Index (CC BY 4.0) · Eurostat and World Bank (CC BY 4.0). Addresses, dates and checksums are in [data/manifest.csv](data/manifest.csv), terms in [DATA_LICENCES.md](DATA_LICENCES.md). The code is under the [MIT licence](LICENSE).

Author: Rahym ([RAHYM203](https://github.com/RAHYM203))
