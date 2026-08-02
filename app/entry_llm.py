# entry_llm.py

"""
==========================================================
ENTRY LLM

Input

- Current Bias
- 3 Minute Data

Output

- BUY / SELL / NO_TRADE
- Swing High
- Swing Low
- MSS
- IDM
- Liquidity Sweep
- Confidence

==========================================================
"""

import pandas as pd

from config import ENTRY_PROMPT

from prompt_builder import (
    load_prompt,
    build_entry_prompt
)

from llm_client import safe_chat


# ---------------------------------------------------------
# Required JSON
# ---------------------------------------------------------

REQUIRED_KEYS = [

    "direction",

    "confidence",

    "swing_high",

    "swing_low",

    "idm",

    "mss",

    "liquidity",

    "reason"

]


VALID_DIRECTION = [

    "BUY",

    "SELL",

    "NO_TRADE"

]


# ---------------------------------------------------------
# Validation
# ---------------------------------------------------------

def validate_entry(result):

    if not isinstance(result, dict):

        raise Exception("LLM returned invalid JSON")

    for key in REQUIRED_KEYS:

        if key not in result:

            raise Exception(f"Missing key : {key}")

    if result["direction"] not in VALID_DIRECTION:

        raise Exception("Invalid Direction")

    result["confidence"] = float(result["confidence"])

    result["swing_high"] = float(result["swing_high"])

    result["swing_low"] = float(result["swing_low"])

    result["idm"] = bool(result["idm"])

    result["mss"] = bool(result["mss"])

    result["liquidity"] = bool(result["liquidity"])

    return result


# ---------------------------------------------------------
# GPT Call
# ---------------------------------------------------------

def call_entry_llm(

    m3_df,

    current_bias

):

    system_prompt = load_prompt(

        ENTRY_PROMPT

    )

    system_prompt, user_prompt = build_entry_prompt(

        m3_df,

        current_bias,

        system_prompt

    )

    result = safe_chat(

        system_prompt,

        user_prompt

    )

    result = validate_entry(result)

    return result


# ---------------------------------------------------------
# Pretty Print
# ---------------------------------------------------------

def print_entry(result):

    print()

    print("=" * 60)

    print("ENTRY ANALYSIS")

    print("=" * 60)

    print("Direction :", result["direction"])

    print("Confidence:", result["confidence"])

    print("Swing High:", result["swing_high"])

    print("Swing Low :", result["swing_low"])

    print("IDM       :", result["idm"])

    print("MSS       :", result["mss"])

    print("Liquidity :", result["liquidity"])

    print("Reason    :", result["reason"])

    print("=" * 60)

    print()



# ---------------------------------------------------------
# Main Function
# ---------------------------------------------------------

from fib import calculate_trade


def calculate_entry(
    m3_df,
    bias_result,
    verbose=True
):
    """
    Parameters
    ----------
    m3_df : DataFrame

    bias_result : dict
        Output from bias_llm.py

    Returns
    -------
    dict
    """

    # ---------------------------------------------
    # Neutral Market
    # ---------------------------------------------

    if bias_result["bias"] == "Neutral":

        return {

            "direction": "NO_TRADE",

            "reason": "Neutral Bias"

        }

    # ---------------------------------------------
    # Ask GPT
    # ---------------------------------------------

    result = call_entry_llm(

        m3_df,

        bias_result["bias"]

    )

    # ---------------------------------------------
    # Reject
    # ---------------------------------------------

    if result["direction"] == "NO_TRADE":

        return result

    # ---------------------------------------------
    # Calculate Fib
    # ---------------------------------------------

    trade = calculate_trade(

        direction=result["direction"],

        swing_high=result["swing_high"],

        swing_low=result["swing_low"]

    )

    # ---------------------------------------------
    # Merge Result
    # ---------------------------------------------

    final = {

        **result,

        **trade

    }

    if verbose:

        print_entry(final)

    return final


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def is_buy(result):

    return result["direction"] == "BUY"


def is_sell(result):

    return result["direction"] == "SELL"


def no_trade(result):

    return result["direction"] == "NO_TRADE"


def get_entry(result):

    return result["entry"]


def get_stoploss(result):

    return result["sl"]


def get_takeprofit(result):

    return result["tp"]