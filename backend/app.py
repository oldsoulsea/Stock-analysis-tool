"""Flask API for stock analysis tool."""

from flask import Flask, jsonify, request
from flask_cors import CORS

from data_fetcher import (
    get_stock_info,
    get_quantitative_metrics,
    get_financial_data_for_projection,
    get_comparable_companies,
    search_tickers,
)
from screener import get_screening_template, score_stock, rank_stocks
from projections import dcf_projection, regression_projection, comparable_company_projection

app = Flask(__name__)
CORS(app)


# ── Search & Info ──────────────────────────────────────────────


@app.route("/api/search")
def api_search():
    """Search for stock tickers."""
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Query parameter 'q' is required"}), 400

    results = search_tickers(query)
    return jsonify(results)


@app.route("/api/stock/<ticker>")
def api_stock_info(ticker):
    """Get basic stock info."""
    try:
        info = get_stock_info(ticker)
        return jsonify(info)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@app.route("/api/stock/<ticker>/metrics")
def api_stock_metrics(ticker):
    """Get quantitative screening metrics for a stock."""
    try:
        metrics = get_quantitative_metrics(ticker)
        return jsonify({"ticker": ticker.upper(), "metrics": metrics})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Screener ───────────────────────────────────────────────────


@app.route("/api/screener/template")
def api_screening_template():
    """Get the screening template with all criteria."""
    template = get_screening_template()
    return jsonify(template)


@app.route("/api/screener/score", methods=["POST"])
def api_score_stock():
    """Score a single stock.

    Body: {"ticker": "AAPL", "qualitative": {"retail_love": true, ...}}
    """
    data = request.get_json()
    if not data or "ticker" not in data:
        return jsonify({"error": "ticker is required"}), 400

    ticker = data["ticker"]
    qualitative = data.get("qualitative", {})

    try:
        result = score_stock(ticker, qualitative)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/screener/rank", methods=["POST"])
def api_rank_stocks():
    """Score and rank multiple stocks.

    Body: {"stocks": [{"ticker": "AAPL", "qualitative": {...}}, ...]}
    """
    data = request.get_json()
    if not data or "stocks" not in data:
        return jsonify({"error": "stocks array is required"}), 400

    scored = []
    for entry in data["stocks"]:
        ticker = entry.get("ticker")
        qualitative = entry.get("qualitative", {})
        if not ticker:
            continue
        try:
            result = score_stock(ticker, qualitative)
            scored.append(result)
        except Exception:
            scored.append({"ticker": ticker, "error": "Failed to fetch data"})

    ranked = rank_stocks([s for s in scored if "error" not in s])
    errors = [s for s in scored if "error" in s]

    return jsonify({"ranked": ranked, "errors": errors})


# ── Projections ────────────────────────────────────────────────


@app.route("/api/projection/<ticker>/dcf", methods=["GET", "POST"])
def api_dcf(ticker):
    """Run DCF projection for a stock.

    Optional POST body: {"growth_rate": 0.15, "discount_rate": 0.10, ...}
    """
    fin_data = get_financial_data_for_projection(ticker)

    overrides = {}
    if request.method == "POST" and request.is_json:
        overrides = request.get_json() or {}

    result = dcf_projection(
        fcf_values=fin_data["fcf_values"],
        shares_outstanding=fin_data["shares_outstanding"],
        growth_rate=overrides.get("growth_rate"),
        discount_rate=overrides.get("discount_rate", 0.10),
        terminal_growth_rate=overrides.get("terminal_growth_rate", 0.03),
        projection_years=overrides.get("projection_years", 5),
    )
    result["stock"] = {
        "ticker": fin_data["ticker"],
        "name": fin_data["name"],
        "current_price": fin_data["current_price"],
    }
    return jsonify(result)


@app.route("/api/projection/<ticker>/regression")
def api_regression(ticker):
    """Run regression projection for a stock."""
    months = request.args.get("months", 12, type=int)
    fin_data = get_financial_data_for_projection(ticker)

    result = regression_projection(
        price_history=fin_data["price_history"],
        projection_months=months,
    )
    result["stock"] = {
        "ticker": fin_data["ticker"],
        "name": fin_data["name"],
    }
    return jsonify(result)


@app.route("/api/projection/<ticker>/comparable")
def api_comparable(ticker):
    """Run comparable company analysis for a stock."""
    fin_data = get_financial_data_for_projection(ticker)
    comps = get_comparable_companies(ticker)

    result = comparable_company_projection(
        target=fin_data,
        comparables=comps,
    )
    result["stock"] = {
        "ticker": fin_data["ticker"],
        "name": fin_data["name"],
        "current_price": fin_data["current_price"],
    }
    return jsonify(result)


@app.route("/api/projection/<ticker>/all")
def api_all_projections(ticker):
    """Run all projection models and return combined results."""
    fin_data = get_financial_data_for_projection(ticker)
    comps = get_comparable_companies(ticker)

    dcf = dcf_projection(
        fcf_values=fin_data["fcf_values"],
        shares_outstanding=fin_data["shares_outstanding"],
    )

    regression = regression_projection(
        price_history=fin_data["price_history"],
    )

    comparable = comparable_company_projection(
        target=fin_data,
        comparables=comps,
    )

    return jsonify({
        "stock": {
            "ticker": fin_data["ticker"],
            "name": fin_data["name"],
            "current_price": fin_data["current_price"],
            "market_cap": fin_data["market_cap"],
            "sector": fin_data["sector"],
            "industry": fin_data["industry"],
        },
        "dcf": dcf,
        "regression": regression,
        "comparable": comparable,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
