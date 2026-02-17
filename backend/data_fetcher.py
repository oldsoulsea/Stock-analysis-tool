"""Fetch financial data from Yahoo Finance using yfinance."""

import yfinance as yf
import pandas as pd
import numpy as np


def get_stock_info(ticker: str) -> dict:
    """Fetch comprehensive stock data for a given ticker."""
    stock = yf.Ticker(ticker)
    info = stock.info

    if not info or info.get("regularMarketPrice") is None:
        raise ValueError(f"Could not fetch data for ticker: {ticker}")

    return {
        "ticker": ticker.upper(),
        "name": info.get("longName", ticker.upper()),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "market_cap": info.get("marketCap"),
        "current_price": info.get("regularMarketPrice"),
        "currency": info.get("currency", "USD"),
        "summary": info.get("longBusinessSummary", ""),
    }


def get_quantitative_metrics(ticker: str) -> dict:
    """Extract quantitative screening metrics for a ticker."""
    stock = yf.Ticker(ticker)
    info = stock.info

    # Revenue growth (YoY)
    revenue_growth = info.get("revenueGrowth")
    if revenue_growth is not None:
        revenue_growth = round(revenue_growth * 100, 2)

    # EPS growth — derive from trailing vs forward EPS
    trailing_eps = info.get("trailingEps")
    forward_eps = info.get("forwardEps")
    eps_growth = None
    if trailing_eps and forward_eps and trailing_eps != 0:
        eps_growth = round(((forward_eps - trailing_eps) / abs(trailing_eps)) * 100, 2)

    # PEG ratio
    peg_ratio = info.get("pegRatio")

    # Price to cash flow
    price_to_cashflow = info.get("priceToOperatingCashflows") or info.get(
        "priceToCashflow"
    )

    # FCF per share growth — derive from cashflow statements
    fcf_per_share_growth = _calc_fcf_per_share_growth(stock)

    # Insider ownership
    insider_pct = info.get("heldPercentInsiders")
    if insider_pct is not None:
        insider_pct = round(insider_pct * 100, 2)

    # Institutional ownership
    institutional_pct = info.get("heldPercentInstitutions")
    if institutional_pct is not None:
        institutional_pct = round(institutional_pct * 100, 2)

    return {
        "revenue_growth": revenue_growth,
        "fcf_per_share_growth": fcf_per_share_growth,
        "eps_growth": eps_growth,
        "peg_ratio": round(peg_ratio, 2) if peg_ratio else None,
        "price_to_cashflow": (
            round(price_to_cashflow, 2) if price_to_cashflow else None
        ),
        "customer_user_growth": None,  # Not available from yfinance; user-provided
        "insider_ownership": insider_pct,
        "institutional_ownership": institutional_pct,
    }


def _calc_fcf_per_share_growth(stock) -> float | None:
    """Calculate FCF per share growth from cashflow statements."""
    try:
        cf = stock.cashflow
        if cf is None or cf.empty:
            return None

        # Free cash flow = operating cash flow - capital expenditure
        if "Free Cash Flow" in cf.index:
            fcf_row = cf.loc["Free Cash Flow"]
        elif "Operating Cash Flow" in cf.index and "Capital Expenditure" in cf.index:
            fcf_row = cf.loc["Operating Cash Flow"] + cf.loc["Capital Expenditure"]
        else:
            return None

        shares = stock.info.get("sharesOutstanding")
        if not shares or shares == 0:
            return None

        fcf_per_share = fcf_row / shares
        values = fcf_per_share.dropna().sort_index(ascending=False)

        if len(values) < 2:
            return None

        latest = values.iloc[0]
        previous = values.iloc[1]
        if previous == 0:
            return None

        growth = ((latest - previous) / abs(previous)) * 100
        return round(growth, 2)
    except Exception:
        return None


def get_financial_data_for_projection(ticker: str) -> dict:
    """Fetch detailed financial data needed for projection models."""
    stock = yf.Ticker(ticker)
    info = stock.info

    # Historical prices (5 years)
    hist = stock.history(period="5y")
    price_history = []
    if not hist.empty:
        weekly = hist["Close"].resample("W").last().dropna()
        price_history = [
            {"date": d.isoformat(), "price": round(float(p), 2)}
            for d, p in weekly.items()
        ]

    # Cash flow data for DCF
    fcf_values = _get_fcf_series(stock)

    return {
        "ticker": ticker.upper(),
        "name": info.get("longName", ticker.upper()),
        "current_price": info.get("regularMarketPrice"),
        "shares_outstanding": info.get("sharesOutstanding"),
        "market_cap": info.get("marketCap"),
        "beta": info.get("beta"),
        "trailing_pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "revenue_growth": info.get("revenueGrowth"),
        "earnings_growth": info.get("earningsGrowth"),
        "profit_margins": info.get("profitMargins"),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "price_history": price_history,
        "fcf_values": fcf_values,
        "total_debt": info.get("totalDebt"),
        "total_cash": info.get("totalCash"),
        "enterprise_value": info.get("enterpriseValue"),
    }


def _get_fcf_series(stock) -> list[dict]:
    """Extract annual FCF values from cashflow statement."""
    try:
        cf = stock.cashflow
        if cf is None or cf.empty:
            return []

        if "Free Cash Flow" in cf.index:
            fcf_row = cf.loc["Free Cash Flow"]
        elif "Operating Cash Flow" in cf.index and "Capital Expenditure" in cf.index:
            fcf_row = cf.loc["Operating Cash Flow"] + cf.loc["Capital Expenditure"]
        else:
            return []

        values = fcf_row.dropna().sort_index()
        return [
            {"year": d.year, "fcf": float(v)}
            for d, v in values.items()
        ]
    except Exception:
        return []


def get_comparable_companies(ticker: str, limit: int = 5) -> list[dict]:
    """Find comparable companies in the same sector/industry."""
    stock = yf.Ticker(ticker)
    info = stock.info
    sector = info.get("sector")
    industry = info.get("industry")

    if not sector:
        return []

    # Use yfinance screener to find peers
    try:
        screener = yf.Screener()
        screener.set_default_body({
            "query": {
                "operator": "AND",
                "operands": [
                    {"operator": "eq", "operands": ["sector", sector]},
                    {"operator": "eq", "operands": ["industry", industry or sector]},
                ],
            },
            "size": limit + 1,
            "sortField": "intradaymarketcap",
            "sortType": "DESC",
        })
        results = screener.response.get("finance", {}).get("result", [{}])
        quotes = results[0].get("quotes", []) if results else []
    except Exception:
        # Fallback: return empty if screener fails
        return []

    comps = []
    for q in quotes:
        t = q.get("symbol", "")
        if t.upper() == ticker.upper():
            continue
        comps.append({
            "ticker": t,
            "name": q.get("longName", t),
            "market_cap": q.get("marketCap"),
            "trailing_pe": q.get("trailingPE"),
            "forward_pe": q.get("forwardPE"),
            "revenue_growth": q.get("revenueGrowth"),
            "profit_margins": q.get("profitMargins"),
        })
        if len(comps) >= limit:
            break

    return comps


def search_tickers(query: str, limit: int = 10) -> list[dict]:
    """Search for tickers matching a query string."""
    try:
        results = yf.Search(query, max_results=limit)
        quotes = results.quotes if hasattr(results, "quotes") else []
        return [
            {
                "ticker": q.get("symbol", ""),
                "name": q.get("longname") or q.get("shortname", ""),
                "exchange": q.get("exchange", ""),
                "type": q.get("quoteType", ""),
            }
            for q in quotes
            if q.get("quoteType") == "EQUITY"
        ]
    except Exception:
        return []
