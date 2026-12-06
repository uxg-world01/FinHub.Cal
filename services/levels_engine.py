import pandas as pd
import numpy as np
from services.data_service import TAService

class LevelsEngine:
    @staticmethod
    def project(df: pd.DataFrame, symbol: str) -> dict:
        df = TAService.enrich(df)
        last = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else last

        O = float(last["open"])
        C = float(last["close"])
        ATR = float(last["atr14"]) if pd.notna(last["atr14"]) else float(last["adr14"])
        ADR = float(last["adr14"]) if pd.notna(last["adr14"]) else ATR

        # Open-anchored ATR levels
        levels = {
            "R3": O + 1.5*ATR,
            "R2": O + 1.0*ATR,
            "R1": O + 0.5*ATR,
            "Open": O,
            "S1": O - 0.5*ATR,
            "S2": O - 1.0*ATR,
            "S3": O - 1.5*ATR,
            "ATR14": ATR,
            "ADR14": ADR,
        }

        # Classic pivots from prior bar
        piv = TAService.classic_pivots(prev)
        for k, v in piv.items():
            levels[f"Pivot_{k}"] = v

        # Expected range from historical open-to-extreme averages
        exp_high = O + float(last["avg_up"]) if pd.notna(last["avg_up"]) else O + ADR/2
        exp_low  = O - float(last["avg_down"]) if pd.notna(last["avg_down"]) else O - ADR/2
        range_est = {"expected_high": exp_high, "expected_low": exp_low,
                     "expected_range": exp_high - exp_low}

        # Opening range breakout (daily candle proxy)
        orb = TAService.opening_range(df)
        orb_levels = {
            "OR_high": orb["or_high"],
            "OR_low": orb["or_low"],
            "long_breakout": orb["or_high"] + 0.5*ATR,
            "short_breakdown": orb["or_low"] - 0.5*ATR,
        }

        # Turning point time windows (session-time based)
        turning_windows = [
            "09:30–10:00 IST / 09:30–10:00 ET (open drive)",
            "11:00–11:30 (first pullback)",
            "13:30–14:00 (mid-session reversal window)",
            "15:00–15:30 (close positioning)",
        ]

        # Simple confluence bias
        bias = "neutral"
        if C > levels["R1"] and C > float(last["ema20"]):
            bias = "bullish above R1"
        elif C < levels["S1"] and C < float(last["ema20"]):
            bias = "bearish below S1"

        return {
            "symbol": symbol,
            "last_close": C,
            "atr": round(ATR, 4),
            "adr": round(ADR, 4),
            "levels": {k: round(float(v), 4) for k, v in levels.items()},
            "range": {k: round(float(v), 4) for k, v in range_est.items()},
            "opening_range": {k: round(float(v), 4) for k, v in orb_levels.items()},
            "turning_time_windows": turning_windows,
            "bias": bias,
            "disclaimer": "Probabilistic projections only. Not financial advice."
        }