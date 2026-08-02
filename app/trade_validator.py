# trade_validator.py

"""
=========================================================
Trade Validator

Responsible for

- One Trade at a Time
- Pending Trade Expiry
- Bias Validation
- Duplicate Trade Filter

=========================================================
"""


# -------------------------------------------------------
# One Trade
# -------------------------------------------------------

def can_open_new_trade(active_trade):

    if active_trade is None:

        return True

    if active_trade["status"] == "CLOSED":

        return True

    return False


# -------------------------------------------------------
# Bias Check
# -------------------------------------------------------

def validate_bias(

    trade,

    current_bias

):

    if trade["direction"] == "BUY":

        return current_bias == "Bullish"

    if trade["direction"] == "SELL":

        return current_bias == "Bearish"

    return False


# -------------------------------------------------------
# BUY Expiry
# -------------------------------------------------------

def buy_expired(

    candle,

    trade

):

    """
    Trade invalid if market
    breaks swing high before
    touching entry.
    """

    return candle["high"] > trade["swing_high"]


# -------------------------------------------------------
# SELL Expiry
# -------------------------------------------------------

def sell_expired(

    candle,

    trade

):

    """
    Trade invalid if market
    breaks swing low before
    touching entry.
    """

    return candle["low"] < trade["swing_low"]


# -------------------------------------------------------
# Pending Expiry
# -------------------------------------------------------

def pending_expired(

    candle,

    trade

):

    if trade["status"] != "PENDING":

        return False

    if trade["direction"] == "BUY":

        return buy_expired(

            candle,

            trade

        )

    return sell_expired(

        candle,

        trade

    )


# -------------------------------------------------------
# Cancel Trade
# -------------------------------------------------------

def cancel_trade(

    candle,

    trade,

    reason="Expired"

):

    trade["status"] = "CANCELLED"

    trade["result"] = reason

    trade["exit_time"] = candle["timestamp"]

    trade["exit_price"] = None

    return trade


# -------------------------------------------------------
# Duplicate Setup
# -------------------------------------------------------

def same_setup(

    old_trade,

    new_signal

):

    if old_trade is None:

        return False

    if old_trade["status"] != "PENDING":

        return False

    return (

        old_trade["direction"] == new_signal["direction"]

        and

        abs(

            old_trade["entry"]

            -

            new_signal["entry"]

        ) < 0.01

    )


# -------------------------------------------------------
# Validate New Signal
# -------------------------------------------------------

def validate_new_signal(

    active_trade,

    signal,

    current_bias

):

    if signal["direction"] == "NO_TRADE":

        return False

    if not validate_bias(

        signal,

        current_bias

    ):

        return False

    if not can_open_new_trade(

        active_trade

    ):

        return False

    if same_setup(

        active_trade,

        signal

    ):

        return False

    return True