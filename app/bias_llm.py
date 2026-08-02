# bias_llm.py

"""
==========================================================
BIAS LLM

Checks

Daily
4H
15 Minute

Returns

Bullish
Bearish
Neutral

==========================================================
"""

import json
import pandas as pd

from config import (
    BIAS_FILE,
    BIAS_PROMPT
)

from llm_client import safe_chat

from prompt_builder import (
    load_prompt,
    build_bias_prompt
)


# ---------------------------------------------------------
# Load Bias CSV
# ---------------------------------------------------------

def load_bias():

    if not BIAS_FILE.exists():

        columns = [

            "bias_time",

            "bias",

            "confidence",

            "daily_bias",

            "4h_bias",

            "15m_bias",

            "reason"

        ]

        return pd.DataFrame(columns=columns)

    df = pd.read_csv(BIAS_FILE)

    df["bias_time"] = pd.to_datetime(df["bias_time"])

    return df


# ---------------------------------------------------------
# Save Bias CSV
# ---------------------------------------------------------

def save_bias(df):

    df.to_csv(

        BIAS_FILE,

        index=False

    )


# ---------------------------------------------------------
# Bias Exists
# ---------------------------------------------------------

def bias_exists(

    bias_time

):

    df = load_bias()

    if len(df) == 0:

        return False

    bias_time = pd.to_datetime(bias_time)

    return (

        df["bias_time"] == bias_time

    ).any()


# ---------------------------------------------------------
# Get Existing Bias
# ---------------------------------------------------------

def get_existing_bias(

    bias_time

):

    df = load_bias()

    bias_time = pd.to_datetime(

        bias_time

    )

    row = df[

        df["bias_time"] == bias_time

    ]

    if len(row) == 0:

        return None

    return row.iloc[0].to_dict()


# ---------------------------------------------------------
# Append Bias
# ---------------------------------------------------------

def append_bias(

    bias_time,

    result

):

    df = load_bias()

    new_row = {

        "bias_time": bias_time,

        "bias": result["bias"],

        "confidence": result["confidence"],

        "daily_bias": result["daily_bias"],

        "4h_bias": result["4h_bias"],

        "15m_bias": result["15m_bias"],

        "reason": result["reason"]

    }

    df = pd.concat(

        [

            df,

            pd.DataFrame([new_row])

        ],

        ignore_index=True

    )

    save_bias(df)



# ---------------------------------------------------------
# Validate JSON
# ---------------------------------------------------------

REQUIRED_KEYS = [

    "bias",

    "confidence",

    "daily_bias",

    "4h_bias",

    "15m_bias",

    "reason"

]


VALID_BIAS = [

    "Bullish",

    "Bearish",

    "Neutral"

]


def validate_result(result):

    if not isinstance(result, dict):

        raise Exception("LLM did not return JSON")

    for key in REQUIRED_KEYS:

        if key not in result:

            raise Exception(f"Missing key : {key}")

    if result["bias"] not in VALID_BIAS:

        raise Exception("Invalid Bias")

    if result["daily_bias"] not in VALID_BIAS:

        raise Exception("Invalid Daily Bias")

    if result["4h_bias"] not in VALID_BIAS:

        raise Exception("Invalid 4H Bias")

    if result["15m_bias"] not in VALID_BIAS:

        raise Exception("Invalid 15M Bias")

    try:

        result["confidence"] = float(result["confidence"])

    except:

        raise Exception("Confidence must be numeric")

    if result["confidence"] < 0:

        result["confidence"] = 0

    if result["confidence"] > 100:

        result["confidence"] = 100

    return result


# ---------------------------------------------------------
# Call GPT
# ---------------------------------------------------------

def call_bias_llm(

    daily_df,

    h4_df,

    m15_df

):

    system_prompt = load_prompt(

        BIAS_PROMPT

    )

    system_prompt, user_prompt = build_bias_prompt(

        daily_df,

        h4_df,

        m15_df,

        system_prompt

    )

    result = safe_chat(

        system_prompt,

        user_prompt

    )

    result = validate_result(result)

    return result


# ---------------------------------------------------------
# Print Result
# ---------------------------------------------------------

def print_bias(result):

    print()

    print("=" * 50)

    print("BIAS")

    print("=" * 50)

    print("Overall :", result["bias"])

    print("Daily   :", result["daily_bias"])

    print("4H      :", result["4h_bias"])

    print("15M     :", result["15m_bias"])

    print("Conf    :", result["confidence"])

    print("Reason  :", result["reason"])

    print("=" * 50)

    print()


# ---------------------------------------------------------
# Main Function
# ---------------------------------------------------------

def calculate_bias(

    bias_time,

    daily_df,

    h4_df,

    m15_df,

    use_cache=True,

    verbose=True

):
    """
    Parameters
    ----------
    bias_time : datetime
        Current 4H candle timestamp

    daily_df : DataFrame

    h4_df : DataFrame

    m15_df : DataFrame

    use_cache : bool

    verbose : bool

    Returns
    -------
    dict
    """

    bias_time = pd.to_datetime(bias_time)

    # ------------------------------------------
    # Cache Check
    # ------------------------------------------

    if use_cache:

        if bias_exists(bias_time):

            result = get_existing_bias(

                bias_time

            )

            result["cached"] = True

            if verbose:

                print()

                print("Bias Loaded From Cache")

                print(result["bias"])

                print()

            return result

    # ------------------------------------------
    # GPT Call
    # ------------------------------------------

    result = call_bias_llm(

        daily_df,

        h4_df,

        m15_df

    )

    # ------------------------------------------
    # Save
    # ------------------------------------------

    append_bias(

        bias_time,

        result

    )

    result["cached"] = False

    if verbose:

        print_bias(result)

    return result


# ---------------------------------------------------------
# Helper
# ---------------------------------------------------------

def get_bias_name(result):

    return result["bias"]


def is_bullish(result):

    return result["bias"] == "Bullish"


def is_bearish(result):

    return result["bias"] == "Bearish"


def is_neutral(result):

    return result["bias"] == "Neutral"



