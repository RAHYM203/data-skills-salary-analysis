"""Minimum group sizes and decision thresholds. Reasons: docs/decisions.md."""

MIN_ROLE_CELL = 30          # respondents needed to show a median for a country and role
MIN_COUNTRY = 100           # data-role respondents needed to show skill gaps for a country
MIN_USERS = 30              # users AND non-users needed for a skill inside a country, role or experience group
MIN_COUNTRY_FE = 10         # smaller countries are pooled as "Other countries" in the models
Z95 = 1.959964

# Decision guide
GAP_WORTHWHILE = 0.05       # an adjusted gap below 5% is not treated as a reason to learn a skill
GAP_LITTLE = 0.10           # "little pay difference" needs the whole 95% interval below +10%
DEMAND_USEFUL = 0.05        # named in at least 5% of data-job ads
DEMAND_COMMON = 0.15        # named in at least 15% of data-job ads
DEMAND_CLOSE = 0.05         # tools within five points of the most requested one count as equally common
