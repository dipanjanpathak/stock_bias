# trade_logger.py

"""
==========================================================
Trade Logger

Save every completed trade into trades.csv

==========================================================
"""

from pathlib import Path

import pandas as pd

from config import TRADE_FILE


# ---------------------------------------------------------
# Columns
# ---------------------------------------------------------

COLUMNS = [

    "trade_id",

    "direction",

    "status",

    "result",

    "created_time",

    "entry_time",

    "exit_time",

    "entry",

    "filled_price",

    "sl",

    "tp",

    "risk",

    "exit_price",

    "swing_high",

    "swing_low",

    "rr",

    "pnl"

]


# ---------------------------------------------------------
# Create Empty CSV
# ---------------------------------------------------------

def initialize_trade_log():

    if Path(TRADE_FILE).exists():

        return

    df = pd.DataFrame(columns=COLUMNS)

    df.to_csv(

        TRADE_FILE,

        index=False

    )


# ---------------------------------------------------------
# PnL
# ---------------------------------------------------------

def calculate_pnl(trade):

    if trade["status"] != "CLOSED":

        return 0

    if trade["direction"] == "BUY":

        if trade["result"] == "TP":

            return trade["tp"] - trade["filled_price"]

        if trade["result"] == "SL":

            return trade["sl"] - trade["filled_price"]

    if trade["direction"] == "SELL":

        if trade["result"] == "TP":

            return trade["filled_price"] - trade["tp"]

        if trade["result"] == "SL":

            return trade["filled_price"] - trade["sl"]

    return 0


# ---------------------------------------------------------
# RR
# ---------------------------------------------------------

def calculate_rr(trade):

    risk = abs(

        trade["filled_price"] -

        trade["sl"]

    )

    reward = abs(

        trade["tp"] -

        trade["filled_price"]

    )

    if risk == 0:

        return 0

    return round(

        reward / risk,

        2

    )


# ---------------------------------------------------------
# Append
# ---------------------------------------------------------

def log_trade(trade):

    initialize_trade_log()

    pnl = calculate_pnl(trade)

    rr = calculate_rr(trade)

    row = {

        "trade_id": trade["trade_id"],

        "direction": trade["direction"],

        "status": trade["status"],

        "result": trade["result"],

        "created_time": trade["created_time"],

        "entry_time": trade["entry_time"],

        "exit_time": trade["exit_time"],

        "entry": trade["entry"],

        "filled_price": trade["filled_price"],

        "sl": trade["sl"],

        "tp": trade["tp"],

        "risk": trade["risk"],

        "exit_price": trade["exit_price"],

        "swing_high": trade["swing_high"],

        "swing_low": trade["swing_low"],

        "rr": rr,

        "pnl": pnl

    }

    df = pd.read_csv(

        TRADE_FILE

    )

    df = pd.concat(

        [

            df,

            pd.DataFrame([row])

        ],

        ignore_index=True

    )

    df.to_csv(

        TRADE_FILE,

        index=False

    )


# ---------------------------------------------------------
# Load
# ---------------------------------------------------------

def load_trades():

    initialize_trade_log()

    return pd.read_csv(

        TRADE_FILE

    )


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def total_trades():

    return len(

        load_trades()

    )


def winning_trades():

    df = load_trades()

    return len(

        df[

            df["result"] == "TP"

        ]

    )


def losing_trades():

    df = load_trades()

    return len(

        df[

            df["result"] == "SL"

        ]

    )


def cancelled_trades():

    df = load_trades()

    return len(

        df[

            df["status"] == "CANCELLED"

        ]

    )
