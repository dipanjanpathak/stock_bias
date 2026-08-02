
# backtest.py



"""
==========================================================
Backtest Engine

Workflow

Load CSV

↓

Create HTF Data

↓

Loop Every 3 Minute Candle

↓

New 4H ?

↓

Bias

↓

Entry

↓

Trade Engine

↓

Trade Logger

==========================================================
"""

import pandas as pd

from bias_llm import calculate_bias

from entry_llm import calculate_entry

from trade_engine import (

    create_trade,

    update_trade,

    is_closed,

    is_pending,

    is_open

)

from trade_logger import (

    log_trade

)

from resample import (

    make_daily,

    make_4h,

    make_15m

)


# -------------------------------------------------------
# Backtest
# -------------------------------------------------------

class Backtester:

    def __init__(self, df):

        self.df = df.copy()

        self.trade = None

        self.current_bias = None

        self.last_4h_time = None

        self.total_signal = 0

        self.total_trade = 0

        self.total_tp = 0

        self.total_sl = 0

        self.total_cancel = 0

        self.total_skip = 0


    # ---------------------------------------------------

    # Current HTF Data

    # ---------------------------------------------------

    def get_htf_data(

        self,

        current_time

    ):

        data = self.df[

            self.df["timestamp"] <= current_time

        ].copy()

        daily = make_daily(data)

        h4 = make_4h(data)

        m15 = make_15m(data)

        return daily, h4, m15


    # ---------------------------------------------------

    # New 4H

    # ---------------------------------------------------

    def is_new_4h(

        self,

        h4

    ):

        if len(h4) == 0:

            return False

        t = h4.iloc[-1]["timestamp"]

        if self.last_4h_time is None:

            self.last_4h_time = t

            return True

        if t != self.last_4h_time:

            self.last_4h_time = t

            return True

        return False


    # ---------------------------------------------------

    # Update Bias

    # ---------------------------------------------------

    def update_bias(

        self,

        daily,

        h4,

        m15

    ):

        bias_time = h4.iloc[-1]["timestamp"]

        self.current_bias = calculate_bias(

            bias_time=bias_time,

            daily_df=daily,

            h4_df=h4,

            m15_df=m15,

            use_cache=True,

            verbose=False

        )

        print()

        print("="*60)

        print("NEW BIAS")

        print(bias_time)

        print(self.current_bias["bias"])

        print("="*60)

        print()



# -------------------------------------------------------
# Create Signal
# -------------------------------------------------------

    def create_signal(

        self,

        current_time

    ):

        # No bias

        if self.current_bias is None:

            return

        # Already have trade

        if self.trade is not None:

            return

        # 3 Minute Data till current candle

        m3 = self.df[

            self.df["timestamp"] <= current_time

        ].copy()

        signal = calculate_entry(

            m3_df=m3,

            bias_result=self.current_bias,

            verbose=False

        )

        if signal["direction"] == "NO_TRADE":

            self.total_skip += 1

            return

        signal["signal_time"] = current_time

        self.trade = create_trade(

            signal

        )

        self.total_signal += 1

        print()

        print("=" * 60)

        print("NEW SIGNAL")

        print("=" * 60)

        print("TIME :", current_time)

        print("SIDE :", signal["direction"])

        print("ENTRY:", signal["entry"])

        print("SL   :", signal["sl"])

        print("TP   :", signal["tp"])

        print("=" * 60)


# -------------------------------------------------------
# Update Existing Trade
# -------------------------------------------------------

    def update_current_trade(

        self,

        candle

    ):

        if self.trade is None:

            return

        self.trade = update_trade(

            candle,

            self.trade

        )

        # -----------------------------
        # Pending
        # -----------------------------

        if is_pending(self.trade):

            return

        # -----------------------------
        # Trade Open
        # -----------------------------

        if is_open(self.trade):

            return

        # -----------------------------
        # Closed / Cancelled
        # -----------------------------

        log_trade(

            self.trade

        )

        if self.trade["status"] == "CANCELLED":

            self.total_cancel += 1

        elif self.trade["result"] == "TP":

            self.total_tp += 1

            self.total_trade += 1

        elif self.trade["result"] == "SL":

            self.total_sl += 1

            self.total_trade += 1

        print()

        print("=" * 60)

        print("TRADE CLOSED")

        print("=" * 60)

        print("RESULT :", self.trade["result"])

        print("ENTRY  :", self.trade["filled_price"])

        print("EXIT   :", self.trade["exit_price"])

        print("=" * 60)

        self.trade = None


# -------------------------------------------------------
# Current Candle
# -------------------------------------------------------

    def process_candle(

        self,

        candle

    ):

        current_time = candle["timestamp"]

        daily, h4, m15 = self.get_htf_data(

            current_time

        )

        # --------------------------
        # Every New 4H Candle
        # --------------------------

        if self.is_new_4h(h4):

            self.update_bias(

                daily,

                h4,

                m15

            )

        # --------------------------
        # Create Signal
        # --------------------------

        self.create_signal(

            current_time

        )

        # --------------------------
        # Update Existing Trade
        # --------------------------

        self.update_current_trade(

            candle

        )



# -------------------------------------------------------
# Summary
# -------------------------------------------------------

    def summary(self):

        print()
        print("=" * 70)
        print("BACKTEST SUMMARY")
        print("=" * 70)

        print(f"Signals           : {self.total_signal}")
        print(f"Completed Trades  : {self.total_trade}")
        print(f"TP                : {self.total_tp}")
        print(f"SL                : {self.total_sl}")
        print(f"Cancelled         : {self.total_cancel}")
        print(f"Skipped           : {self.total_skip}")

        if self.total_trade > 0:

            win_rate = round(

                self.total_tp /

                self.total_trade * 100,

                2

            )

        else:

            win_rate = 0

        print(f"Win Rate          : {win_rate}%")

        print("=" * 70)

        if self.trade is not None:

            print()
            print("Open Trade Remaining")

            print(self.trade)

            print()


# -------------------------------------------------------
# Run
# -------------------------------------------------------

    def run(self):

        print()

        print("=" * 70)

        print("BACKTEST STARTED")

        print("=" * 70)

        self.df = self.df.sort_values(

            "timestamp"

        ).reset_index(

            drop=True

        )

        total = len(

            self.df

        )

        for i, (_, candle) in enumerate(

            self.df.iterrows(),

            start=1

        ):

            self.process_candle(

                candle

            )

            # Progress

            if i % 500 == 0:

                percent = round(

                    i / total * 100,

                    2

                )

                print(

                    f"{i}/{total}  ({percent}%)"

                )

        self.summary()

        print()

        print("=" * 70)

        print("BACKTEST FINISHED")

        print("=" * 70)

        print()


# -------------------------------------------------------
# Helper
# -------------------------------------------------------

def run_backtest(

    df

):

    engine = Backtester(

        df

    )

    engine.run()

    return engine


# -------------------------------------------------------
# Example
# -------------------------------------------------------

if __name__ == "__main__":

    from data_manager import load_csv

    from config import DATA_FILE

    df = load_csv(

        DATA_FILE

    )

    run_backtest(

        df

    )