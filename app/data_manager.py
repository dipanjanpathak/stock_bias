# data_manager.py

"""
==========================================================
Data Manager
==========================================================

Handles

- Load CSV
- Save CSV
- Update CSV
- Remove Duplicate
- Sort Timestamp

==========================================================
"""

from pathlib import Path

import pandas as pd

from config import HISTORICAL_DATA_FILE


# ---------------------------------------------------------
# Load CSV
# ---------------------------------------------------------

def load_csv():

    """
    Load historical CSV.

    Returns
    -------
    DataFrame
    """

    if not HISTORICAL_DATA_FILE.exists():

        return pd.DataFrame()

    df = pd.read_csv(HISTORICAL_DATA_FILE)

    if "timestamp" in df.columns:

        df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


# ---------------------------------------------------------
# Save CSV
# ---------------------------------------------------------

def save_csv(df):

    """
    Save dataframe into CSV.
    """

    df.to_csv(

        HISTORICAL_DATA_FILE,

        index=False

    )


# ---------------------------------------------------------
# Remove Duplicate
# ---------------------------------------------------------

def remove_duplicate(df):

    """
    Remove duplicate timestamp.
    """

    if len(df) == 0:

        return df

    df = df.drop_duplicates(

        subset="timestamp",

        keep="last"

    )

    return df


# ---------------------------------------------------------
# Sort Timestamp
# ---------------------------------------------------------

def sort_timestamp(df):

    """
    Sort dataframe by timestamp.
    """

    if len(df) == 0:

        return df

    df = df.sort_values(

        by="timestamp"

    )

    df = df.reset_index(

        drop=True

    )

    return df


# ---------------------------------------------------------
# Update CSV
# ---------------------------------------------------------

def update_csv(new_df):

    """
    Merge old CSV with new dataframe.

    Automatically

    - append
    - remove duplicate
    - sort
    - save

    Returns updated dataframe.
    """

    old_df = load_csv()

    if len(old_df) == 0:

        final_df = new_df.copy()

    else:

        final_df = pd.concat(

            [

                old_df,

                new_df

            ],

            ignore_index=True

        )

    final_df = remove_duplicate(final_df)

    final_df = sort_timestamp(final_df)

    save_csv(final_df)

    return final_df


# ---------------------------------------------------------
# Last Timestamp
# ---------------------------------------------------------

def get_last_timestamp():

    """
    Return latest timestamp
    from stored CSV.
    """

    df = load_csv()

    if len(df) == 0:

        return None

    return df["timestamp"].max()


# ---------------------------------------------------------
# Data Exists
# ---------------------------------------------------------

def data_exists():

    """
    Check whether CSV exists
    and contains data.
    """

    if not HISTORICAL_DATA_FILE.exists():

        return False

    df = load_csv()

    return len(df) > 0