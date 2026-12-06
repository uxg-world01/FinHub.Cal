import requests
from config import Config

class NewsService:
    @staticmethod
    def get_news(symbol: str, limit: int = 8) -> list:
        articles = []
        # Finnhub company news
        if Config.FINNHUB_KEY:
            try:
                url = "https://finnhub.io/api/v1/company-news"
                params = {"symbol": symbol, "from": "2026-11-01",
                          "to": "2026-12-05", "token": Config.FINNHUB_KEY}
                r = requests.get(url, params=params, timeout=10).json()
                for a in r[:limit]:
                    articles.append({
                        "headline": a.get("headline"),
                        "source": a.get("source"),
                        "url": a.get("url"),
                        "datetime": a.get("datetime"),
                    })
            except Exception as e:
                articles.append({"error": f"Finnhub news: {e}"})

        # Alpha Vantage news sentiment (fallback / supplement)
        if not articles and Config.ALPHAVANTAGE_KEY:
            try:
                url = "https://www.alphavantage.co/query"
                params = {"function": "NEWS_SENTIMENT", "tickers": symbol,
                          "limit": limit, "apikey": Config.ALPHAVANTAGE_KEY}
                r = requests.get(url, params=params, timeout=10).json()
                for a in r.get("feed", [])[:limit]:
                    articles.append({
                        "headline": a.get("title"),
                        "source": a.get("source"),
                        "url": a.get("url"),
                        "sentiment": a.get("overall_sentiment_label"),
                    })
            except Exception as e:
                articles.append({"error": f"AlphaVantage news: {e}"})

        if not articles:
            articles.append({"note": "No news API key configured or no results."})
        return articles