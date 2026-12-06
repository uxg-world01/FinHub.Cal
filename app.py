from flask import Flask, render_template, request, jsonify
from config import Config
from services.data_service import DataService
from services.levels_engine import LevelsEngine
from services.news_service import NewsService

app = Flask(__name__)
app.config.from_object(Config)
Config.validate()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    symbol = (data.get("symbol") or "").strip().upper()
    if not symbol:
        return jsonify({"error": "Symbol required"}), 400

    try:
        df = DataService.get_ohlcv(symbol, period="1y", interval="1d")
        analysis = LevelsEngine.project(df, symbol)
        quote = DataService.get_live_quote(symbol)
        news = NewsService.get_news(symbol, limit=6)
        analysis["live_quote"] = quote
        analysis["news"] = news
        analysis["asset_type"] = DataService.infer_asset_type(symbol)
        return jsonify(analysis)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=False, port=5000)