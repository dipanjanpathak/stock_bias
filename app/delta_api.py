# delta_api.py

"""
==========================================
Delta Exchange Historical Data Downloader
==========================================

Only downloads historical candle data.

No Trading API
No Order Execution

Author : Dipanjan Project
"""

import requests
import pandas as pd
from datetime import datetime
from config import *


BASE_URL = "https://api.india.delta.exchange/v2/history/candles"


def datetime_to_unix(date_string: str):
    """
    Convert YYYY-MM-DD into unix timestamp
    """

    dt = datetime.strptime(date_string, "%Y-%m-%d")

    return int(dt.timestamp())


def unix_to_datetime(ts):

    return datetime.utcfromtimestamp(ts)


def download_chunk(start_ts, end_ts, resolution="3m"):
    """
    Download one chunk of historical data
    """

    params = {

        "symbol": SYMBOL,

        "resolution": resolution,

        "start": start_ts,

        "end": end_ts

    }

    response = requests.get(BASE_URL, params=params)

    response.raise_for_status()

    data = response.json()

    return data