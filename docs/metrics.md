# Metric definitions

The metrics used in the charts, documents and dashboard, with their formulas and main caveats.

| Metric | Definition and formula | Main caveat |
| --- | --- | --- |
| Data professional (survey) | A respondent who works for pay and whose main role is data or business analyst, data scientist, machine learning specialist, AI/ML engineer or data engineer. Exact wording per year: [mapping/survey_roles.csv](../mapping/survey_roles.csv). | People choose their own role. "Business analyst" is part of one survey option and cannot be separated. |
| Data professional (ads) | An ad whose short title in the dataset is one of eight data titles. [mapping/ad_roles.csv](../mapping/ad_roles.csv). | The short title was assigned by the dataset's author. |
| Skill (survey) | The respondent ticked that they worked with the tool in the past year. | Use, not level of knowledge. |
| Skill (ads) | The tool's name was found in the ad text. | A named tool may be optional or a company-wide list. |
| Annual pay (survey) | Stated total yearly pay before tax, in US dollars at Stack Overflow's rate × US consumer prices in June 2026 ÷ US consumer prices in June of the survey year. Kept if 1,000 to 1,000,000 USD and within a factor of 8 of the country median. | Self-reported, includes bonuses; not stated by many. |
| Advertised pay (ads) | Yearly pay in the ad (the middle of a range, as given in the dataset), US employers' figures only, 2023 dollars. | Only about one US ad in eight shows any pay. Never combined with survey pay. |
| Typical pay (pay tables) | Median, 25th and 75th percentile of annual pay of employees. Self-employed people are included in the skill models (with a control) but not here, because their income is not a salary. | Volunteers; small groups in most countries. |
| Purchasing-power pay | Pay in the country's currency ÷ World Bank PPP factor × US price change to June 2026. One unit buys about what one US dollar buys in the United States. | The 2026 factor is my extension of the 2025 factor. |
| Experience | Years of work experience; where not asked or left empty, years of professional coding. Groups: 0-4, 5-9, 10 or more. | The two questions differ slightly. |
| Raw gap | (geometric mean pay of users ÷ geometric mean pay of non-users) − 1, from a regression of the logarithm of pay on the skill alone. | Mixes the skill with country, seniority and role. |
| Adjusted gap | exp(b) − 1, where b is the skill's coefficient in a regression of the logarithm of pay on all studied skills, country, year, experience, role, education, company size, work setting, employment type and number of other tools. | Adjusts only for what the survey records. Not a causal effect. |
| 95% interval | exp(b ± 1.96 × robust standard error) − 1. | Covers sampling error, not bias in who answers. |
| Skill demand | Ads naming the skill ÷ ads that list at least one skill, by country and role, 2023. | One year only, so no trend by skill. |
| Demand index | Indeed job postings on a given day, seasonally adjusted, 1 February 2020 = 100, averaged over the days of each week. | Shows change, not number of jobs. Levels cannot be compared between countries. |
| Change in demand | Average index of the last four weeks ÷ average of the same four weeks a year earlier − 1. Under 5%: "about the same". 5% to 10%: "slightly" higher or lower. 10% or more: higher or lower. | One country's index covers all data and analytics jobs. |
| ICT specialists' share of ads | Eurostat, share of online job ads for ICT specialists (table isoc_sk_oja1). | A much wider group than data professionals; statistics under development. |
| Official earnings | Eurostat, mean annual gross earnings 2022, "Professionals" (ISCO group 2), firms with 10 or more staff. | Includes doctors, teachers, lawyers. Only a check on country ranking. |
| Not enough data | Shown when a group is below the minimum: 30 people for a pay median; 100 data professionals for a country's skill gaps; 30 users and 30 non-users of the skill in the country, in the role and in the experience group. | A missing value is not evidence of no gap. |

## Which skills are studied

These rules were written before looking at pay and are applied in [sql/08_skill_selection.sql](../sql/08_skill_selection.sql). A skill must be

1. used by at least 10% of data professionals in the survey, or named in at least 10% of data-job ads; and
2. named in at least 1% of ads, so that somebody is hiring for it; and
3. among the 25 with the highest average of the two shares (or the only share available).

The full ranking, with the skills that missed the cut, is in [skill_selection.csv](../results/skill_selection.csv). Closely related tools share a name (for example "PyTorch / TensorFlow / Keras") because the sources name them differently: [mapping/skills.csv](../mapping/skills.csv).
