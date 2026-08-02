import json
import pandas as pd
import requests
import time
import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

# ==========================
# CONFIG
# ==========================

SYMBOL = "PAXGUSD"
DAILY_CANDLES = 150
WEEKLY_CANDLES = 20
H4_FETCH_CANDLES = 100
H4_LOOKBACK = 20


BACKTEST_DAYS = 5

MODEL = "gpt-5"
TEMPERATURE = 0

# ==========================
# LOAD ENV
# ==========================

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# ==========================
# LLM
# ==========================

llm = ChatOpenAI(
    model=MODEL,
    temperature=TEMPERATURE,
    api_key=OPENAI_API_KEY
)


# ==========================
# DELTA
# ==========================

# ==========================
# DELTA API
# ==========================

BASE_URL = "https://api.india.delta.exchange/v2/history/candles"

# ==========================
# DATA
# ==========================

def get_df(resolution, candles):

    end = int(time.time())

    # Convert candle count into days
    if resolution == "1d":
        days = candles

    elif resolution == "1w":
        days = candles * 7

    elif resolution == "4h":
        days = (candles * 4) / 24
        days = int(days) + 1

    else:
        raise Exception("Unsupported resolution")

    start = end - int(days * 24 * 60 * 60)

    params = {
        "resolution": resolution,
        "symbol": SYMBOL,
        "start": start,
        "end": end
    }

    response = requests.get(BASE_URL, params=params)

    if response.status_code != 200:
        raise Exception(response.text)

    data = response.json()

    if not data["success"]:
        raise Exception(data)

    candles_data = data["result"]

    df = pd.DataFrame(candles_data)

    if df.empty:
        raise Exception("No data returned from Delta API")

    df["time"] = pd.to_datetime(df["time"], unit="s")

    df = df[
        [
            "time",
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]
    ]

    df = df.sort_values("time").reset_index(drop=True)

    # Keep exact candle count
    df = df.tail(candles).reset_index(drop=True)

    return df



daily = get_df("1d", DAILY_CANDLES)
weekly = get_df("1w", WEEKLY_CANDLES)
h4 = get_df("4h", H4_FETCH_CANDLES)


print(f"Daily   : {len(daily)}")
print(f"Weekly  : {len(weekly)}")
print(f"4H      : {len(h4)}")

# ==========================
# SYSTEM PROMPT
# ==========================

SYSTEM = """
You are an expert ICT / Smart Money Concept trader.

You will receive:

- Last 20 Weekly candles
- Last 150 Daily candles
- Last 20 Four Hour candles

Your task:

1. Predict the NEXT 4H candle bias.
2. Predict today's Daily Bias.
3. Give a safe target zone for the next 4H move.
4. Give an invalidation level where the bias becomes wrong.
5. Suggest action: Long / Short / No Trade.

Rules:

- Never use future candles.
- Never guess unseen candles.
- Use ONLY supplied historical data.
- Analyse Weekly -> Daily -> 4H.

Return ONLY valid JSON.

Example:
{
    "4_hour_bias":"Bullish",
    "confidence":84,
    "today_daily_bias":"Bullish",
    "safe_target":"4100-4110",
    "invalidation":"4035",
    "action":"Buy",
    "reason":"4H bullish BOS after liquidity sweep."
}
"""
# ==========================
# LOOP
# ==========================
start = max(H4_LOOKBACK, len(h4) - (BACKTEST_DAYS * 6))

predictions = []

for i in range(start, len(h4)):

    current_time = h4.iloc[i-1]["time"]
    next_time = h4.iloc[i]["time"]

    h4_slice = h4.iloc[i-H4_LOOKBACK:i]

    daily_slice = (
    daily[daily.time < current_time]
    .tail(DAILY_CANDLES)
)

    weekly_slice = (
    weekly[weekly.time < current_time]
    .tail(WEEKLY_CANDLES)
)

    prompt = f"""
Current Closed 4H Candle

{current_time}

Predict the NEXT 4H candle starting at

{next_time}
=====================

WEEKLY (Last 20)

{weekly_slice.to_csv(index=False)}

=====================

DAILY (Last 150)

{daily_slice.to_csv(index=False)}

=====================

4H (Last 20)

{h4_slice.to_csv(index=False)}

=====================

Predict ONLY:

1. The NEXT UNFORMED 4H candle bias.
2. Today's overall Daily Bias.

The prediction must be for the NEXT 4H candle that starts after the current time.

Return ONLY JSON in this format:

{{
    "4_hour_bias":"Bullish",
    "confidence":84,
    "today_daily_bias":"Bullish",
    "safe_target":"4100-4110",
    "invalidation":"4035",
    "action":"Buy",
    "reason":"...",
    "prediction_time":"{next_time.strftime("%Y-%m-%d %H:%M")}"
}}
"""

    print("=" * 80)
    

    print("Predicting NEXT 4H Candle:", next_time)

    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM),
            HumanMessage(content=prompt)
        ]
    )

    text = response.content.strip()

    try:

        result = json.loads(text)

    except Exception:

        result = {
    "4_hour_bias": "Parse Error",
    "4_hour_confidence": 0,
    "today_daily_bias": "Unknown",
    "reason": text
}

    result["analysis_date"] = current_time.strftime("%Y-%m-%d")
    result["analysis_time"] = current_time.strftime("%H:%M")

    result["prediction_date"] = next_time.strftime("%Y-%m-%d")
    result["prediction_time"] = next_time.strftime("%H:%M")
    predictions.append(result)

    print(json.dumps(result, indent=4))

# ==========================
# SAVE
# ==========================  

df = pd.DataFrame(predictions)
# Rename columns
df = df.rename(columns={
    "analysis_time": "4H analysis_time",
    "prediction_time": "4H prediction_time",
    "4_hour_bias": "4H_bias"
})

# Reorder columns
df = df[
[
"analysis_date",
"prediction_date",
"today_daily_bias",
"4H analysis_time",
"4H prediction_time",
"4H_bias",
"confidence",
"safe_target",
"invalidation",
"action",
"reason"
]
]

df.to_csv("GOLD_bias.csv", index=False)

print("\nSaved -> GOLD_bias.csv")