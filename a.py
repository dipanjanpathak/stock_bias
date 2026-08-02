import pandas as pd
# ==========================
# SAVE
# ==========================
df = pd.read_csv("bias_predictions.csv")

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
        "reason"
    ]
]

df.to_csv("Bias_predictions4H.csv", index=False)

print("\nSaved -> Bias_predictions4H.csv")