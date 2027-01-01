'''works out the profit and loss when we buy and hold nifty till expiry'''
from dataclasses import dataclass
from typing import Literal
from datetime import date

from core.charges import buy_charges, expiry_charges, get_rates

@dataclass(frozen=True)
class Trade:
    option_type:Literal["call", "put"]
    strike:float
    premium:float #price paid per unit 
    quantity:int #units, not lots
    buy_date:date
    expiry:date

    def __post_init__(self)->None:
        if self.option_type not in ("call", "put"):
            raise ValueError(f'option type must be call or put, got {self.option_type}')
        if self.strike<=0 or self.premium<=0:
            raise ValueError('Strike and Premium should be more than 0')
        if self.expiry<self.buy_date:
            raise ValueError("Expiry date can't be before Buy date")

def value_at_expiry(trade:Trade, closing_price:float)->float:
    if trade.option_type == 'call':
        return max(0.0, closing_price-trade.strike)
    return max(0.0, trade.strike-closing_price)
#a call gains when nifty ends above the strike


def profit_at(trade: Trade, closing_price:float)->float:
    value = value_at_expiry(trade,closing_price)
    recieved = value * trade.quantity
    paid = trade.premium * trade.quantity
    charges = (
        buy_charges(trade.premium, trade.quantity, trade.buy_date).total+
        expiry_charges(value, trade.quantity, trade.expiry).total
    )
    return round(recieved-paid-charges,2)

#worst case scenario
def max_loss(trade:Trade)->float:
    return -profit_at(trade, trade.strike)

#break-even
def break_even(trade:Trade)->float:
    tax = get_rates(trade.expiry).stt_expiry
    value_needed = max_loss(trade)/(trade.quantity*(1-tax))
    if trade.option_type == "call":
        return round(trade.strike + value_needed,2) #profit if market goes up (call)
    return round(trade.strike-value_needed,2) #profit if market goes down (put)