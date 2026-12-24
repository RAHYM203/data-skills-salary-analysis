# Data quality

What the data can answer, what was wrong with it, and what I did about it. Counts come from [sql/10_audit.sql](../sql/10_audit.sql).

## The five problems that mattered most

| Problem | Size | What I did | Effect if ignored |
| --- | --- | --- | --- |
| US job ads filed under "Sudan", because the country column copies the search location | 21,781 ads | Moved to the United States. 17,815 name a US place and none names Sudan; 3,966 name no place and came through the same search. No other country has this fault ([check](../results/audit_ads_place_check.csv)) | Sudan would look like a leading data market |
| Most advertised pay outside the US comes from one website and looks calculated, not offered | 3,954 of 4,614 yearly figures (86%) | Left out everywhere, including 1,021 US ads from that site | A website's guesses would count as employers' offers |
| Monthly pay entered as yearly pay | All roles: 1,027 answers in 2023, 423 in 2026 | Removed when pay is more than 8 times below the country median. Not multiplied by 12, because nobody can tell which are monthly | Tested: gaps stay clear with a factor of 4 or no rule |
| Many people do not state pay | See the table below | Not filled in. Checked by giving more weight to people like those who stay silent | AWS moves from +10.8% to +11.6% |
| Library question dropped in 2025 (Spark, pandas, PyTorch, scikit-learn, Hadoop) | No data for 2025-2026 | Modelled on 2023-2024 and labelled | Missing answers would look like "nobody uses Spark" |

### How do I know the pay outside the US is calculated?

It is my inference; the dataset does not say so. The ten most common values cover 54% of the site's yearly figures outside the US. The same amounts turn up everywhere: exactly 147,500 USD in 59 countries. Employers in India, Poland and Portugal do not offer identical dollar salaries.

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

| Year | All responses | Data roles | Working | State pay | Pay 1k to 1m USD | Within a factor of 8 of country median | Usable (experience and tools known) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | 89,184 | 3,673 | 3,535 | 2,346 | 2,305 | 2,267 | 2,259 |
| 2024 | 65,437 | 2,665 | 2,478 | 1,218 | 1,183 | 1,159 | 1,153 |
| 2025 | 49,191 | 2,372 | 2,096 | 1,310 | 1,273 | 1,235 | 1,162 |
| 2026 | 30,903 | 1,436 | 1,253 | 734 | 707 | 688 | 527 |
| **Total** | **234,715** | **10,146** | **9,362** | **5,608** | **5,468** | **5,349** | **5,101** |

Share of working respondents who do not state pay:

| Year | Analyst | Scientist / ML | Engineer | Other roles |
| --- | ---: | ---: | ---: | ---: |
| 2023 | 44% | 35% | 26% | 35% |
| 2024 | 57% | 53% | 46% | 58% |
| 2025 | 43% | 39% | 34% | 45% |
| 2026 | 45% | 42% | 38% | 50% |

Among data roles this runs from 24% in France to 55% in India ([all countries](../results/audit_pay_missing_by_country.csv)). AWS users leave pay out a little less often than others:

| Year | Data professionals who answered the tool questions | AWS users without pay | Others without pay |
| --- | ---: | ---: | ---: |
| 2023 | 3,514 | 30% | 37% |
| 2024 | 2,402 | 47% | 52% |
| 2025 | 1,553 | 18% | 23% |
| 2026 | 709 | 19% | 23% |

<details><summary>Smaller survey problems</summary>

| Problem | Treatment | Could it change a conclusion? |
| --- | --- | --- |
| Pay under 1,000 or over 1,000,000 USD (2026: 365 and 25 of 12,557 workers with pay, all roles) | Removed | No, see the [checks](findings.md#does-it-depend-on-how-it-is-measured) |
| Paid in another currency than the country's (50 data-role answers in 2023, 13 in 2026) | Kept, with Stack Overflow's dollar figure. For purchasing power it is turned into local currency at the survey's rate | No |
| Databricks first asked in 2024 | Modelled on 2024-2026 | Smaller sample |
| "Years coding professionally" dropped in 2025 | Total work experience where stated, otherwise professional coding years | Little: for 2024 respondents who gave both, the median difference is zero |
| Full-time and part-time no longer separated from 2025 | Employees who are not full-time students and report no paid work under 30 hours count as full-time | Little |
| "AI/ML engineer" became its own role in 2025 | Joined with data scientist, as in the 2023-2024 option | No, tested by leaving them out |
| Some people stop before the tool questions in 2025-2026 | Left out: a blank is "unknown", not "does not use it" | Possibly, if people who stop early differ |
| The same person may answer in several years | Cannot be detected. Each year is also modelled alone | Intervals may be slightly too narrow |
| Exact copies of an answer in data roles | None found | No |

</details>

## Job ads

| Country | Ads | Share with any pay | Yearly pay | of which from Ai-Jobs.net | of which other sites |
| --- | ---: | ---: | ---: | ---: | ---: |
| United States | 228,073 | 12.3% | 17,389 | 1,021 | 16,368 |
| India | 51,088 | 1.1% | 582 | 569 | 13 |
| United Kingdom | 40,375 | 0.7% | 287 | 253 | 34 |
| France | 39,922 | 0.6% | 237 | 230 | 7 |
| Germany | 27,694 | 0.9% | 257 | 250 | 7 |
| Spain | 25,100 | 0.6% | 144 | 136 | 8 |
| Singapore | 23,696 | 0.4% | 98 | 94 | 4 |
| Netherlands | 20,631 | 0.4% | 87 | 86 | 1 |
| Italy | 17,013 | 0.3% | 47 | 45 | 2 |
| Canada | 16,029 | 3.2% | 463 | 159 | 304 |
| Mexico | 15,139 | 0.8% | 111 | 99 | 12 |
| Poland | 14,793 | 1.4% | 200 | 189 | 11 |

<details><summary>Smaller problems in the ads</summary>

| Problem | Size | Treatment |
| --- | --- | --- |
| Few ads state pay | 12.3% of US ads, under 4% elsewhere (countries with 2,000 or more ads) | Pay analysis limited to the US. Ads with pay are a selected group, led by states with pay-disclosure laws |
| Repeated ads | 111,337 in data roles | One copy kept per company, title, place and skill list, preferably one that states pay. Without the ads whose first copy gave no pay, the AWS gap is +2.5% instead of +2.3% |
| No skills listed | 117,037 ads | Left out of skill shares and the pay model, because an empty list may mean that no skill was recognised |
| No clear place, mostly remote | 70,597 ads | Kept in worldwide figures, left out of country figures |
| Hourly pay | 10,662 ads | Left out, then added at 2,080 hours a year as a check. The AWS and BigQuery gaps are no longer clear, Spark and Snowflake are |

</details>

## Demand index

| Check | Result |
| --- | --- |
| Gaps | None: every day from 1 February 2020 to 4 December 2026 is present |
| Coverage | "Data & Analytics" for the US, UK, Germany, Canada and Australia. France only has "Software Development", so it gets no forecast |
| Largest weekly move | Australia 0.27 on the log scale, about a quarter; Germany 0.07 |
| Revisions | Against the file published a year earlier, past values moved by 5.5 points on average in Australia, 3.9 in Canada and 0.5 in the US, so backtests on today's file look slightly too good |

## Prices and official statistics

- Purchasing-power factors end in 2025. For 2026 they are moved forward with monthly consumer prices. Australia, New Zealand, Serbia and Ukraine have no such prices, so their 2025 factor is kept.
- 49 countries are mapped by name. Everyone else is kept as "Other countries" without a purchasing-power figure. These countries also share one median for the pay limit, which is crude. Leaving them out moves the AWS gap from +10.8% to +9.3%.
- Survey pay ranks 16 European countries almost as official earnings do (rank correlation 0.94). The official figure is Eurostat's average for all "Professionals" in 2022, a much wider group.

## Sources

| Source | Size | Period | Licence |
| --- | --- | --- | --- |
| Stack Overflow Developer Survey 2023 | 89,184 survey answers | 2023 | ODbL 1.0 |
| Stack Overflow Developer Survey 2024 | 65,437 survey answers | 2024 | ODbL 1.0 |
| Stack Overflow Developer Survey 2025 | 49,191 survey answers | 2025 | ODbL 1.0 |
| Stack Overflow Developer Survey 2026 | 30,903 survey answers | 2026 | ODbL 1.0 |
| data_jobs, job ads collected by Luke Barousse | 785,741 job ads | 2023-01-01 to 2023-12-31 | Apache-2.0 |
| Indeed Hiring Lab job postings index, December 2026 | 1,344,462 daily index values | 2020-02-01 to 2026-12-04 | CC BY 4.0 |
| Indeed Hiring Lab, the same index one year earlier | 993,888 daily index values | 2020-02-01 to 2025-12-12 | CC BY 4.0 |
| World Bank purchasing power parities | 685 yearly factors | 2022 to 2025 | CC BY 4.0 |
| World Bank consumer prices | 5,526 monthly price index values | 2023M01 to 2026M08 | CC BY 4.0 |
| Eurostat online job ads for ICT specialists | 8,885 quarterly values | 2019-Q4 to 2026-Q3 | CC BY 4.0 |
| Eurostat Structure of Earnings Survey 2022 | 648 yearly earnings values | 2022 | CC BY 4.0 |

Addresses, download dates and checksums are in [data/manifest.csv](../data/manifest.csv), licence terms in [DATA_LICENCES.md](../DATA_LICENCES.md). The older Indeed file is used only to measure revisions, the Eurostat job-ad share only as background in the dashboard.
