# trade_engine.py

"""
==========================================================
Trade Engine

Responsibilities

1. Wait for Entry
2. Open Trade
3. Monitor TP
4. Monitor SL
5. Return Trade Result

==========================================================
"""

import uuid

import pandas as pd

from trade_validator import cancel_trade, pending_expired


# -------------------------------------------------------
# Create Trade
# -------------------------------------------------------

def create_trade(signal):

    trade = {

        "trade_id": str(uuid.uuid4())[:8],

        "status": "PENDING",

        "direction": signal["direction"],

        "entry": signal["entry"],

        "sl": signal["sl"],

        "tp": signal["tp"],

        "risk": signal["risk"],
        "swing_high": signal["swing_high"],
        "swing_low": signal["swing_low"],

        "entry_time": None,

        "exit_time": None,

        "exit_price": None,

        "result": None,
        "filled_price": None,
        
        "created_time": signal.get("signal_time"),

    }

    return trade


# -------------------------------------------------------
# Entry Trigger
# -------------------------------------------------------

# -------------------------------------------------------
# Entry Trigger
# -------------------------------------------------------

def check_entry(candle, trade):
    """
    Check whether the current candle touches the entry price.

    If entry price is inside the candle's High-Low range,
    the trade becomes OPEN.
    """

    # Trade must be pending
    if trade["status"] != "PENDING":
        return trade

    low = candle["low"]
    high = candle["high"]
    entry = trade["entry"]

    # Entry touched
    if low <= entry <= high:

        trade["status"] = "OPEN"

        trade["entry_time"] = candle["timestamp"]

        trade["filled_price"] = entry

    return trade


# -------------------------------------------------------
# BUY Exit
# -------------------------------------------------------

def check_buy_exit(candle,trade):
    if trade["status"] != "OPEN":

        return trade

    low = candle["low"]

    high = candle["high"]

    if low <= trade["sl"]:

        trade["status"] = "CLOSED"

        trade["result"] = "SL"

        trade["exit_price"] = trade["sl"]

        trade["exit_time"] = candle["timestamp"]

        return trade

    if high >= trade["tp"]:

        trade["status"] = "CLOSED"

        trade["result"] = "TP"

        trade["exit_price"] = trade["tp"]

        trade["exit_time"] = candle["timestamp"]

        return trade

    return trade


# -------------------------------------------------------
# SELL Exit
# -------------------------------------------------------

def check_sell_exit(candle,trade):
    if trade["status"] != "OPEN":

        return trade

    low = candle["low"]

    high = candle["high"]

    if high >= trade["sl"]:

        trade["status"] = "CLOSED"

        trade["result"] = "SL"

        trade["exit_price"] = trade["sl"]

        trade["exit_time"] = candle["timestamp"]

        return trade

    if low <= trade["tp"]:

        trade["status"] = "CLOSED"

        trade["result"] = "TP"

        trade["exit_price"] = trade["tp"]

        trade["exit_time"] = candle["timestamp"]

        return trade

    return trade


from config import INTRABAR_PRIORITY


# -------------------------------------------------------
# Same Candle TP + SL
# -------------------------------------------------------

def resolve_intrabar(
    candle,
    trade
):
    """
    Both TP and SL touched
    in same candle.
    """

    low = candle["low"]
    high = candle["high"]

    direction = trade["direction"]

    if direction == "BUY":

        sl_hit = low <= trade["sl"]
        tp_hit = high >= trade["tp"]

    else:

        sl_hit = high >= trade["sl"]
        tp_hit = low <= trade["tp"]

    if not (sl_hit and tp_hit):

        return None

    if INTRABAR_PRIORITY.upper() == "SL":

        return {"result":"SL",
                "price":trade["sl"]}

    return {"result":"TP",
            "price":trade["tp"]}


# -------------------------------------------------------
# Update Trade
# -------------------------------------------------------

# -------------------------------------------------------
# Update Trade (FINAL)
# -------------------------------------------------------

def update_trade(
    candle,
    trade
):
    """
    Update trade using current candle.

    Handles

    Pending

    Entry

    Same candle TP/SL

    Future candle TP/SL
    """

    # -------------------------------------
    # Already Closed
    # -------------------------------------

    if trade["status"] in ["CLOSED","CANCELLED"]:

        return trade

    # -------------------------------------
    # Pending
    # -------------------------------------

    if trade["status"] == "PENDING":

        if pending_expired(candle,trade):

            return cancel_trade(candle,trade,reason="Swing Broken")

        trade = check_entry(

        candle,

        trade

    )

    if trade["status"] == "PENDING":

        return trade

       
        # Entry triggered

        # Continue checking same candle

    # -------------------------------------
    # OPEN
    # -------------------------------------

    conflict = resolve_intrabar(

    candle,

    trade

)

    if conflict is not None:

        trade["status"]="CLOSED"

        trade["result"]=conflict["result"]

        trade["exit_price"]=conflict["price"]

        trade["exit_time"]=candle["timestamp"]

        return trade

    # -------------------------------------
    # BUY
    # -------------------------------------

    if trade["direction"] == "BUY":

        return check_buy_exit(

            candle,

            trade

        )

    # -------------------------------------
    # SELL
    # -------------------------------------

    return check_sell_exit(

        candle,

        trade

    )
# -------------------------------------------------------
# Helpers
# -------------------------------------------------------

def is_pending(trade):

    return trade["status"] == "PENDING"


def is_open(trade):

    return trade["status"] == "OPEN"


def is_closed(trade):

    return trade["status"] == "CLOSED"


def trade_result(trade):

    return trade["result"]



