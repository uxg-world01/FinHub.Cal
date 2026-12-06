# FinHub.Cal

FinHub.Cal is a Flask web app for exploring market levels and daily range projections. Enter a ticker to view estimated support/resistance levels, an expected range, a simple directional bias, and available market news.

> Projections are informational estimates, not financial advice.

## Features

- One year of daily OHLCV history and a current quote from yfinance.
- ATR/ADR-based levels and an expected daily range.
- Classic pivot levels calculated from the prior daily candle.
- A simple bias based on the latest close, R1/S1, and EMA20.
- News lookup through Finnhub, with Alpha Vantage as a fallback when configured.
- A browser dashboard and a JSON analysis endpoint.
- A `/health` endpoint for container health checks.

The current opening-range calculation uses the first daily candle in the fetched history as a proxy; it does not calculate a true intraday opening range.

## Requirements

- Python 3.12 or Docker with its engine running.
- Internet access for yfinance and configured news providers.

## Run locally (Windows PowerShell)

From the project directory:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The local `app.py` runner is for development; the Docker image uses Gunicorn.

Market history and quotes currently use yfinance, so the app can run without API keys. To enable news providers, add keys to `.env`:

| Variable | Current use |
| --- | --- |
| `FINNHUB_API_KEY` | Finnhub company-news requests |
| `ALPHAVANTAGE_API_KEY` | Alpha Vantage news fallback |
| `SECRET_KEY` | Loaded into Flask configuration; no login/session feature currently uses it |
| `TWELVE_DATA_API_KEY` | Loaded in configuration, not currently used by the request flow |
| `FMP_API_KEY` | Loaded in configuration, not currently used by the request flow |
| `NEWS_API_KEY` | Loaded in configuration, not currently used by the request flow |

Keep real credentials in `.env`; do not commit them. `.env` is excluded from Docker build context. `.env.example` contains placeholders only.

## Run with Docker

Make sure Docker Desktop (or another Docker engine) is running. Build from the project directory:

```powershell
docker build -t finhub-cal .
```

If you created `.env`, start the container with those settings:

```powershell
docker run --rm --name finhub-cal -p 8000:8000 --env-file .env finhub-cal
```

Otherwise, omit `--env-file .env`; the app uses yfinance for market data without API keys.

Open [http://localhost:8000](http://localhost:8000). Check container health at [http://localhost:8000/health](http://localhost:8000/health).

## API

Analyze a symbol with a JSON `POST` request:

```powershell
$body = @{ symbol = "AAPL" } | ConvertTo-Json
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/api/analyze `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

The response includes the symbol, asset type, latest close, live quote, projected levels, expected range, opening-range proxy, bias, turning-time windows, news, and a disclaimer. An empty symbol returns HTTP 400; data-fetch or analysis failures return HTTP 500.

Ticker examples: `AAPL`, `BTC-USD`, `EURUSD=X`, and `RELIANCE.NS`. Availability and symbol conventions depend on yfinance.

## Project layout

```text
app.py                  Flask routes and API
config.py               Environment and provider-key configuration
services/
  data_service.py       yfinance history, quotes, and asset-type inference
  levels_engine.py      Projection and bias calculations
  ta_service.py         Technical-indicator and pivot calculations
  news_service.py       Finnhub and Alpha Vantage news
templates/
  index.html            Dashboard markup
static/
  script.js             Dashboard API calls and rendering
  style.css             Dashboard styles
Dockerfile              Multi-stage production image
requirements.txt        Python dependencies
```

## Development workflow

- Change routes and request/response behavior in `app.py`.
- Change market-data retrieval or symbol handling in `services/data_service.py`.
- Change projection formulas in `services/levels_engine.py`; indicator helpers are in `services/ta.service.py`.
- Change news provider behavior in `services/news_service.py`.
- Change the dashboard in `templates/index.html` and `static/`.
- After changing Python dependencies, update `requirements.txt` and rebuild the image.

## Recommended improvements

1. **Use real intraday data for opening-range analysis.** Add interval and exchange/session settings, handle market time zones and holidays, and avoid presenting daily-bar proxies as intraday levels.
2. **Wire up the configured market-data providers.** Implement provider selection/fallback for Finnhub, Alpha Vantage, Twelve Data, and FMP (or remove unused settings); report data source and timestamp in API responses.
3. **Make analysis reproducible and testable.** Add unit tests for indicator/level calculations and API tests with mocked provider responses; add historical backtesting and projection-quality metrics before treating levels as signals.
4. **Improve resilience and API validation.** Validate JSON and ticker input, set provider timeouts, normalize upstream errors, and add caching/rate limits to reduce repeated requests and provider throttling.
5. **Improve news handling.** Use a rolling date window, normalize provider results, and either integrate `NEWS_API_KEY` or remove the unused setting.
6. **Make results easier to interpret.** Add price charts with levels overlaid, timeframe controls, and visible data-source/as-of labels.
7. **Add personalized workflows.** Consider watchlists, saved analyses, and configurable alerts; these would require persistence and, for per-user data, authentication.

