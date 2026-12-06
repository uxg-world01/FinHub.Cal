import yfinance as yf
import pandas as pd
import requests
from config import Config


class DataService:
    @staticmethod
    def infer_asset_type(symbol: str) -> str:
        s = symbol.upper()
        if s.endswith("=X") or "/" in s:
            return "forex"
        if s.endswith("-USD") or s in {"BTC", "ETH", "SOL", "XRP"}:
            return "crypto"
        if s.endswith(".NS") or s.endswith(".BO"):
            return "indian_stock"
        return "stock"

    @classmethod
    def get_ohlcv(cls, symbol: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
        asset = cls.infer_asset_type(symbol)
        if asset == "crypto" and "-" not in symbol:
            symbol = f"{symbol}-USD"
        try:
            df = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=False)
            if df.empty:
                raise ValueError("empty dataframe")
            df = df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]
            df.dropna(inplace=True)
            return df
        except Exception as e:
            raise RuntimeError(f"Data fetch failed for {symbol}: {e}")

    @classmethod
    def get_live_quote(cls, symbol: str) -> dict:
        try:
            t = yf.Ticker(symbol)
            info = t.fast_info
            return {
                "symbol": symbol,
                "price": round(info.get("last_price", 0), 4),
                "prev_close": round(info.get("previous_close", 0), 4),
                "open": round(info.get("open", 0), 4),
            }
        except Exception:
            return {}


class TAService:
    @staticmethod
    def enrich(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        prev_close = df["close"].shift(1)
        tr = pd.concat([
            df["high"] - df["low"],
            (df["high"] - prev_close).abs(),
            (df["low"] - prev_close).abs(),
        ], axis=1).max(axis=1)

        df["atr14"] = tr.rolling(14).mean()
        df["adr14"] = (df["high"] - df["low"]).rolling(14).mean()
        df["ema20"] = df["close"].ewm(span=20, adjust=False).mean()

        up = (df["high"] - df["open"]).clip(lower=0)
        down = (df["open"] - df["low"]).clip(lower=0)
        df["avg_up"] = up.rolling(14).mean()
        df["avg_down"] = down.rolling(14).mean()

        return df

    @staticmethod
    def classic_pivots(bar: pd.Series) -> dict:
        h, l, c = float(bar["high"]), float(bar["low"]), float(bar["close"])
        p = (h + l + c) / 3.0
        return {
            "P": p,
            "R1": 2 * p - l, "R2": p + (h - l), "R3": h + 2 * (p - l),
            "S1": 2 * p - h, "S2": p - (h - l), "S3": l - 2 * (h - p),
        }

    @staticmethod
    def opening_range(df: pd.DataFrame) -> dict:
        last = df.iloc[-1]
        return {"or_high": float(last["high"]), "or_low": float(last["low"])}