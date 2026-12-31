#works out the charges on a nifty trade on zerodha
from dataclasses import dataclass
from datetime import date
from math import floor

@dataclass (frozen=True)
class Rates:
    start: date #day when these rates apply
    exchange_fee : float #NSE fee, on the premium
    stt_sell: float #tax on the premium when we sell (by the central gov.)
    stt_expiry: float #tax on the final value when we hold to expiry

#oldest first, we'll add newest at last
RATES = [
    Rates(date(2024,10,1), exchange_fee=0.0003553, stt_sell=0.0010, stt_expiry=0.00125),
    Rates(date(2026,4,1), exchange_fee=0.0003553, stt_sell=0.0015, stt_expiry=0.0015),
]

#rates below will stay the same
BROKERAGE = 20.0      # rupees per order
SEBI_FEE = 0.000001   # Rs 10 per crore
STAMP_DUTY = 0.00003  # only when buying
GST = 0.18            # on brokerage, exchange fee and SEBI fee

#this will fetch the rates and also verify their dates
def get_rates(on:date) -> Rates:
    for rate in sorted(RATES, key=lambda r: r.start, reverse=True):
        if on>=rate.start:
            return rate
    raise ValueError(f"we only have rates from {RATES[0].start} onwards")

def nearest_rupee(amount:float) -> float:
    """Round an amount to the nearest rupee, with halves rounded up."""
    return float(floor(amount + 0.5))

#the different fees
@dataclass(frozen=True)
class Charges:
    brokerage:float
    exchange_fee:float = 0.0
    sebi_fee:float = 0.0
    stamp_duty:float = 0.0
    stt:float = 0.0

    @property
    def gst(self)->float:
        return GST * (self.brokerage + self.exchange_fee + self.sebi_fee)

    @property
    def total(self) -> float:
        tax = self.gst+self.stt+self.stamp_duty
        fees = self.brokerage+self.exchange_fee+self.sebi_fee

        return round(tax+fees,2)

def check_inputs(price: float, quantity: int) -> None:
    """Stop bad numbers before they turn into wrong charges."""
    if price < 0:
        raise ValueError(f"price can't be negative, got {price}")
    if quantity <= 0:
        raise ValueError(f"quantity must be more than 0, got {quantity}")

#different charges
def buy_charges(premium:float, quantity:int, on:date) -> Charges:
    check_inputs(premium, quantity)
    value = premium*quantity
    return Charges(
        brokerage=BROKERAGE,
        exchange_fee=value*get_rates(on).exchange_fee,
        sebi_fee=SEBI_FEE*value,
        stamp_duty=value*STAMP_DUTY,
    )

def sell_charges(premium: float, quantity: int, on: date) -> Charges:
    """Charges for selling an option before it expires."""
    check_inputs(premium, quantity)
    value = premium * quantity
    rates = get_rates(on)
    return Charges(
        brokerage=BROKERAGE,
        exchange_fee=value * rates.exchange_fee,
        sebi_fee=value * SEBI_FEE,
        stt=nearest_rupee(value * rates.stt_sell),
    )


def expiry_charges(final_value: float, quantity: int, on: date) -> Charges:
    """Charges for a buyer who holds the option until it expires.

    final_value is the in-the-money amount per unit (settlement price - strike),
    not the last traded price.
    """
    check_inputs(final_value, quantity)
    value = final_value * quantity
    return Charges(
        brokerage=BROKERAGE,
        stt=nearest_rupee(value * get_rates(on).stt_expiry),
    )