import pandas as pd
import pandas_ta as ta


def analyze_signals(df: pd.DataFrame) -> str:
    if len(df) < 30:
        return "hold"

    df = df.copy()
    df["RSI"] = ta.rsi(df["close"], length=14)
    df["EMA_20"] = ta.ema(df["close"], length=20)
    df["AVG_VOL"] = df["volume"].rolling(window=10).mean()

    last_row = df.iloc[-1]

    if (
        last_row["close"] > last_row["EMA_20"]
        and last_row["volume"] > last_row["AVG_VOL"] * 1.5
        and last_row["RSI"] < 60
    ):
        return "buy"

    if last_row["close"] < last_row["EMA_20"]:
        return "sell"

    return "hold"
