from dataclasses import replace
from datetime import date

import pytest

from core.payoff import Trade, break_even, max_loss, profit_at

CALL = Trade(
    option_type="call",
    strike=25200,
    premium=79.70,
    quantity=65,
    buy_date=date(2026, 12, 31),
    expiry=date(2027, 1, 5),
)
PUT = replace(CALL, option_type="put", strike=24800)


def test_call_profit():
    # get 200 * 65 = 13000, paid 5180.50, charges 25.93 + 43.60
    assert profit_at(CALL, 25400) == 7749.97


def test_put_profit_when_nifty_falls():
    # also worth 200 per unit, so the same profit as the call
    assert profit_at(PUT, 24600) == 7749.97


@pytest.mark.parametrize("closing_price", [25200, 25000, 20000])
def test_call_never_loses_more_than_max_loss(closing_price):
    # paid 5180.50, charges 25.93 + 23.60
    assert profit_at(CALL, closing_price) == -5230.03
    assert max_loss(CALL) == 5230.03


def test_break_even_levels():
    assert break_even(CALL) == 25280.58
    assert break_even(PUT) == 24719.42


@pytest.mark.parametrize("trade", [CALL, PUT])
def test_profit_is_about_zero_at_break_even(trade):
    # not exactly zero, because STT is rounded to a whole rupee
    assert abs(profit_at(trade, break_even(trade))) < 1


@pytest.mark.parametrize(
    "bad",
    [
        {"option_type": "future"},
        {"strike": 0},
        {"premium": 0},
        {"expiry": date(2026, 12, 30)},
    ],
)
def test_bad_trades_fail(bad):
    with pytest.raises(ValueError):
        replace(CALL, **bad)