# fib.py

"""
==========================================================
Fibonacci Utility

LLM returns only:

- Swing High
- Swing Low
- Direction

Python calculates:

- 0.618 Entry
- 0.786 Stop Loss
- 1:5 Take Profit

==========================================================
"""

from config import (
    ENTRY_FIB,
    STOPLOSS_FIB,
    ENTRY_BUFFER,
    SL_BUFFER,
    RISK_REWARD,
)


# -------------------------------------------------------
# BUY
# -------------------------------------------------------

def calculate_buy_levels(
    swing_high: float,
    swing_low: float,
):
    """
    Calculate Buy Entry, SL and TP
    """

    price_range = swing_high - swing_low

    entry = swing_high - (price_range * ENTRY_FIB)

    stop = swing_high - (price_range * STOPLOSS_FIB)

    entry += ENTRY_BUFFER

    stop -= SL_BUFFER

    risk = entry - stop

    tp = entry + (risk * RISK_REWARD)

    return {

        "direction": "BUY",

        "entry": round(entry, 2),

        "sl": round(stop, 2),

        "tp": round(tp, 2),

        "risk": round(risk, 2)

    }


# -------------------------------------------------------
# SELL
# -------------------------------------------------------

def calculate_sell_levels(
    swing_high: float,
    swing_low: float,
):
    """
    Calculate Sell Entry, SL and TP
    """

    price_range = swing_high - swing_low

    entry = swing_low + (price_range * ENTRY_FIB)

    stop = swing_low + (price_range * STOPLOSS_FIB)

    entry -= ENTRY_BUFFER

    stop += SL_BUFFER

    risk = stop - entry

    tp = entry - (risk * RISK_REWARD)

    return {

        "direction": "SELL",

        "entry": round(entry, 2),

        "sl": round(stop, 2),

        "tp": round(tp, 2),

        "risk": round(risk, 2)

    }


# -------------------------------------------------------
# MASTER
# -------------------------------------------------------

def calculate_trade(
    direction: str,
    swing_high: float,
    swing_low: float,
):
    """
    Main function
    """

    direction = direction.upper()

    if direction == "BUY":

        return calculate_buy_levels(
            swing_high,
            swing_low
        )

    elif direction == "SELL":

        return calculate_sell_levels(
            swing_high,
            swing_low
        )

    else:

        raise ValueError(
            "Direction must be BUY or SELL"
        )