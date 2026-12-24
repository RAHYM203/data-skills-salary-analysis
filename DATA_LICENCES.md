# Data sources and licences

The MIT licence in [LICENSE](LICENSE) covers the code only. The data keeps its own terms. Raw survey, ads and Indeed files are not in this repository; the download script fetches them from their publishers.

| Source | Licence | Used for |
| --- | --- | --- |
| Stack Overflow Annual Developer Survey 2023, 2024, 2025, 2026, <https://survey.stackoverflow.co> | [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | Pay, skills, roles |
| Data jobs dataset by Luke Barousse, <https://huggingface.co/datasets/lukebarousse/data_jobs> | [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) | Skills and pay in job ads, 2023 |
| Indeed Hiring Lab, Job Postings Index, <https://github.com/hiring-lab/job_postings_tracker> | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Demand index |
| World Bank: purchasing power parities for household consumption (PA.NUS.PRVT.PP) and Global Economic Monitor consumer prices | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Price and currency adjustment |
| Eurostat: isoc_sk_oja1, Structure of Earnings Survey 2022 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Context and cross-check |

Files in `results/` that are computed from the Stack Overflow survey, and the survey figures in `docs/data.js`, contain information from the Stack Overflow Annual Developer Survey, which is made available under the Open Database License (ODbL) 1.0. These derived tables are offered under the same licence.

Data was filtered, recoded, converted to June 2026 prices and aggregated. The publishers do not endorse this analysis.

The charts and the dashboard use the Inter typeface by The Inter Project Authors, under the [SIL Open Font License 1.1](src/skillpay/fonts/OFL.txt).
