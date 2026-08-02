# main.py

"""
==========================================================
AI XAUTUSDT BACKTEST

Workflow

1. Download Data
2. Update CSV
3. Load CSV
4. Run Backtest

==========================================================
"""

from datetime import datetime

from config import (
    START_DATE,
    END_DATE,
    DATA_FILE
)

from delta_api import fetch_history

from data_manager import (
    load_csv,
    update_csv,
    sort_timestamp,
    remove_duplicate
)

from backtest import run_backtest


# --------------------------------------------------------
# Download Data
# --------------------------------------------------------

def update_market_data():

    print()
    print("=" * 70)
    print("DOWNLOADING MARKET DATA")
    print("=" * 70)

    df_new = fetch_history(

        start_date=START_DATE,

        end_date=END_DATE

    )

    print(f"Downloaded : {len(df_new)} candles")

    update_csv(

        DATA_FILE,

        df_new

    )

    remove_duplicate(

        DATA_FILE

    )

    sort_timestamp(

        DATA_FILE

    )

    df = load_csv(

        DATA_FILE

    )

    print(f"Total CSV : {len(df)} candles")

    print()

    return df


# --------------------------------------------------------
# Main
# --------------------------------------------------------

def main():

    start = datetime.now()

    print()
    print("=" * 70)
    print("AI BACKTEST")
    print("=" * 70)

    # ---------------------------------------
    # Update CSV
    # ---------------------------------------

    df = update_market_data()

    # ---------------------------------------
    # Safety
    # ---------------------------------------

    if len(df) == 0:

        print("No market data found.")

        return

    # ---------------------------------------
    # Run Backtest
    # ---------------------------------------

    engine = run_backtest(

        df

    )

    # ---------------------------------------
    # Finish
    # ---------------------------------------

    end = datetime.now()

    print()
    print("=" * 70)
    print("FINISHED")
    print("=" * 70)

    print("Started :", start)

    print("Finished:", end)

    print("Duration:", end - start)

    print("=" * 70)

    return engine


# --------------------------------------------------------
# Run
# --------------------------------------------------------

if __name__ == "__main__":

    main()