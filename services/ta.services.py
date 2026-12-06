import pandas as pd
import numpy as np

class TAService:
    @staticmethod
    def enrich(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["atr14"] = df.ta.atr(length=14)
        df["adr14"] = (df["high"] - df["low"]).rolling(14).mean()
        df["avg_up"] = (df["high"] - df["open"]).rolling(14).mean()
        df["avg_down"] = (df["open"] - df["low"]).rolling(14).mean()
        df["ema20"] = df.ta.ema(length=20)
        df["ema50"] = df.ta.ema(length=50)
        df["rsi14"] = df.ta.rsi(length=14)
        return df

    @staticmethod
    def classic_pivots(prev: pd.Series) -> dict:
        P = (prev["high"] + prev["low"] + prev["close"]) / 3
        R1 = 2*P - prev["low"]
        S1 = 2*P - prev["high"]
        R2 = P + (prev["high"] - prev["low"])
        S2 = P - (prev["high"] - prev["low"])
        R3 = prev["high"] + 2*(P - prev["low"])
        S3 = prev["low"] - 2*(prev["high"] - P)
        return {"P":P,"R1":R1,"R2":R2,"R3":R3,"S1":S1,"S2":S2,"S3":S3}

    @staticmethod
    def opening_range(df: pd.DataFrame, minutes: int = 15) -> dict:
        # For daily df, use first candle as OR; for intraday, slice first N minutes
        first = df.iloc[0]
        return {"or_high": first["high"], "or_low": first["low"],
                "or_range": first["high"] - first["low"]}