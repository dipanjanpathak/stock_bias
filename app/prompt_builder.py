# prompt_builder.py


"""
==========================================================
Prompt Builder

Converts pandas DataFrame into compact prompt text
for LLM.

Used by

- bias_llm.py
- entry_llm.py

==========================================================
"""

from pathlib import Path

import pandas as pd


# -------------------------------------------------------
# Load Prompt
# -------------------------------------------------------

def load_prompt(prompt_path):
    """
    Read prompt text file.
    """

    prompt_path = Path(prompt_path)

    with open(prompt_path, "r", encoding="utf-8") as f:

        return f.read()


# -------------------------------------------------------
# Keep Last N Candles
# -------------------------------------------------------

def last_candles(df, n=200):
    """
    Return last N candles.
    """

    if len(df) <= n:

        return df.copy()

    return df.tail(n).copy()


# -------------------------------------------------------
# Compact DataFrame
# -------------------------------------------------------

def dataframe_to_csv_text(df):
    """
    Convert dataframe into compact CSV string.
    """

    if df.empty:

        return "NO DATA"

    temp = df.copy()

    temp["timestamp"] = temp["timestamp"].astype(str)

    columns = [

        "timestamp",

        "open",

        "high",

        "low",

        "close",

        "volume"

    ]

    temp = temp[columns]

    csv_text = temp.to_csv(

        index=False

    )

    return csv_text


# -------------------------------------------------------
# Bias Prompt
# -------------------------------------------------------

def build_bias_prompt(

    daily_df,

    h4_df,

    m15_df,

    system_prompt,

    candle_limit=60

):
    """
    Build user prompt for bias analysis.
    """

    daily = dataframe_to_csv_text(

        last_candles(

            daily_df,

            candle_limit

        )

    )

    h4 = dataframe_to_csv_text(

        last_candles(

            h4_df,

            candle_limit

        )

    )

    m15 = dataframe_to_csv_text(

        last_candles(

            m15_df,

            candle_limit

        )

    )

    user_prompt = f"""

DAILY

{daily}

================================================

4H

{h4}

================================================

15 MINUTE

{m15}

"""

    return system_prompt, user_prompt


# -------------------------------------------------------
# Entry Prompt
# -------------------------------------------------------

def build_entry_prompt(

    m3_df,

    bias,

    system_prompt,

    candle_limit=200

):
    """
    Build prompt for entry analysis.
    """

    recent = dataframe_to_csv_text(

        last_candles(

            m3_df,

            candle_limit

        )

    )

    user_prompt = f"""

Current Bias

{bias}

========================================

3 Minute Data

{recent}

"""

    return system_prompt, user_prompt