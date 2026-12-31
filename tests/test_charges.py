from datetime import date

import pytest

from core.charges import (
    buy_charges,
    expiry_charges,
    get_rates,
    nearest_rupee,
    sell_charges,
)

NEW_RATES_DAY = date(2026, 6, 1)  # after the 1 Apr 2026 STT change
OLD_RATES_DAY = date(2025, 6, 1)  # between 1 Oct 2024 and 1 Apr 2026


# --- buying ---

def test_buy_75_at_100():
    # value 7500: brokerage 20 + NSE 2.66475 + SEBI 0.0075
    # + stamp 0.225 + GST 4.081005 = 26.978255
    assert buy_charges(100, 75, NEW_RATES_DAY).total == 26.98


def test_buy_has_no_stt():
    assert buy_charges(100, 75, NEW_RATES_DAY).stt == 0.0


# --- selling ---

def test_sell_75_at_100_new_rates():
    # STT 7500 * 0.15% = 11.25, rounded to 11
    c = sell_charges(100, 75, NEW_RATES_DAY)
    assert c.stt == 11.0
    assert c.total == 37.75


def test_sell_75_at_100_old_rates():
    # STT 7500 * 0.10% = 7.50, a half, rounded up to 8
    c = sell_charges(100, 75, OLD_RATES_DAY)
    assert c.stt == 8.0
    assert c.total == 34.75


def test_sell_has_no_stamp_duty():
    assert sell_charges(100, 75, NEW_RATES_DAY).stamp_duty == 0.0


# --- holding to expiry ---

def test_expiry_in_the_money():
    # 50 in the money * 75 = 3750; STT 0.15% = 5.625 -> 6
    # brokerage 20 + GST 3.6 + STT 6 = 29.6
    c = expiry_charges(50, 75, NEW_RATES_DAY)
    assert c.stt == 6.0
    assert c.total == 29.6


# --- picking the right rates ---

def test_rates_change_on_1_april_2026():
    assert get_rates(date(2026, 3, 31)).stt_sell == 0.0010
    assert get_rates(date(2026, 4, 1)).stt_sell == 0.0015


def test_first_rates_day_is_included():
    assert get_rates(date(2024, 10, 1)).stt_sell == 0.0010


def test_date_before_our_rates_fails():
    with pytest.raises(ValueError):
        buy_charges(100, 75, date(2024, 9, 30))


# --- bad inputs ---

@pytest.mark.parametrize("make", [buy_charges, sell_charges, expiry_charges])
def test_negative_price_fails(make):
    with pytest.raises(ValueError):
        make(-1, 75, NEW_RATES_DAY)


@pytest.mark.parametrize("make", [buy_charges, sell_charges, expiry_charges])
@pytest.mark.parametrize("quantity", [0, -75])
def test_bad_quantity_fails(make, quantity):
    with pytest.raises(ValueError):
        make(100, quantity, NEW_RATES_DAY)


# --- rounding ---

@pytest.mark.parametrize(
    "amount, expected",
    [(2.4, 2.0), (2.5, 3.0), (2.6, 3.0), (0.0, 0.0)],
)
def test_nearest_rupee(amount, expected):
    assert nearest_rupee(amount) == expected
