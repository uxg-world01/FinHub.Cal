import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    FINNHUB_KEY = os.getenv("FINNHUB_API_KEY")
    ALPHAVANTAGE_KEY = os.getenv("ALPHAVANTAGE_API_KEY")
    TWELVE_DATA_KEY = os.getenv("TWELVE_DATA_API_KEY")
    FMP_KEY = os.getenv("FMP_API_KEY")
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")

    @classmethod
    def validate(cls):
        if not any([cls.FINNHUB_KEY, cls.ALPHAVANTAGE_KEY,
                    cls.TWELVE_DATA_KEY, cls.FMP_KEY]):
            print("⚠️ No market data API key found. YFinance fallback only.")
        if not cls.NEWS_API_KEY:
            print("⚠️ NEWS_API_KEY missing — news panel disabled.")