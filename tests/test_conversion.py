"""Currency and purchasing-power conversion against a worked example."""
import pytest


def test_hand_calculated_polish_salary(con):
    """200,000 PLN a year, Poland, survey of 2025.

    Survey rate 2025:           1 PLN = 0.2729 USD   ->  54,580 USD
    Back to local currency:     54,580 / 0.2729      ->  200,000 PLN
    World Bank PPP factor 2025: 2.063158 PLN per international dollar
                                200,000 / 2.063158   ->  96,939 international dollars of 2025
    US prices June 2025 to June 2026: 152.9133 / 147.7944 = 1.034635
                                96,939 * 1.034635    ->  100,296 international dollars of 2026
    Wrong method (USD / PPP):   54,580 / 2.063158    ->  26,455, almost four times too low
    """
    rate = con.execute("SELECT usd_per_local FROM clean.survey_rate WHERE currency = 'PLN' AND survey_year = 2025").fetchall()[0][0]
    ppp = con.execute("SELECT ppp FROM clean.ppp WHERE iso2 = 'PL' AND survey_year = 2025").fetchall()[0][0]
    inflation = con.execute("SELECT to_2026 FROM clean.us_prices WHERE survey_year = 2025").fetchall()[0][0]
    assert rate == pytest.approx(0.2729, abs=1e-5)
    assert ppp == pytest.approx(2.063158, abs=1e-6)
    assert inflation == pytest.approx(1.034635, abs=1e-5)
    rows = con.execute("""SELECT pay_usd_nominal, pay_ppp_2026 FROM clean.respondent
                          WHERE survey_year = 2025 AND iso2 = 'PL' AND pay_currency = 'PLN'
                            AND pay_local_reported = 200000""").fetchall()
    assert rows, "no matching respondent"
    for usd, purchasing_power in rows:
        assert usd == pytest.approx(54580, abs=2)
        assert purchasing_power == pytest.approx(100296, rel=5e-4)


def test_us_pay_is_unchanged_by_purchasing_power(con):
    worst = con.execute("""SELECT max(abs(pay_ppp_2026 / pay_usd_2026 - 1)) FROM clean.respondent WHERE iso2 = 'US'""").fetchall()[0][0]
    assert worst < 1e-6


def test_price_levels_are_plausible(con):
    """PPP factor times exchange rate is the price level relative to the US."""
    low, high = con.execute("""SELECT min(ppp * survey_rate), max(ppp * survey_rate) FROM clean.respondent
                               WHERE is_data_role AND ppp IS NOT NULL""").fetchall()[0]
    assert 0.1 < low and high < 1.6
