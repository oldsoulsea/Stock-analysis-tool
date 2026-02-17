"""Projection models for estimating future stock value.

Three methods:
1. DCF (Discounted Cash Flow)
2. Regression (linear trend on historical prices)
3. Comparable Company Analysis
"""

import numpy as np
from scipy import stats


def dcf_projection(
    fcf_values: list[dict],
    shares_outstanding: int,
    growth_rate: float | None = None,
    discount_rate: float = 0.10,
    terminal_growth_rate: float = 0.03,
    projection_years: int = 5,
) -> dict:
    """Discounted Cash Flow valuation.

    Args:
        fcf_values: List of {"year": int, "fcf": float} from historical data.
        shares_outstanding: Number of shares outstanding.
        growth_rate: Assumed annual FCF growth rate. If None, derived from historical data.
        discount_rate: WACC or required rate of return (default 10%).
        terminal_growth_rate: Long-term perpetual growth rate (default 3%).
        projection_years: Number of years to project (default 5).

    Returns:
        Dict with intrinsic value per share, projected FCFs, and assumptions.
    """
    if not fcf_values or not shares_outstanding:
        return {"error": "Insufficient data for DCF analysis"}

    # Sort by year and use the most recent FCF as base
    sorted_fcf = sorted(fcf_values, key=lambda x: x["year"])
    base_fcf = sorted_fcf[-1]["fcf"]

    if base_fcf <= 0:
        return {"error": "Negative or zero FCF — DCF not applicable"}

    # Derive growth rate from historical data if not provided
    if growth_rate is None:
        if len(sorted_fcf) >= 2:
            fcfs = [f["fcf"] for f in sorted_fcf if f["fcf"] > 0]
            if len(fcfs) >= 2:
                rates = []
                for i in range(1, len(fcfs)):
                    if fcfs[i - 1] > 0:
                        rates.append((fcfs[i] - fcfs[i - 1]) / fcfs[i - 1])
                growth_rate = np.mean(rates) if rates else 0.10
                # Cap growth rate to reasonable bounds
                growth_rate = max(-0.05, min(growth_rate, 0.40))
            else:
                growth_rate = 0.10
        else:
            growth_rate = 0.10

    # Project future FCFs
    projected_fcfs = []
    for year in range(1, projection_years + 1):
        projected_fcf = base_fcf * ((1 + growth_rate) ** year)
        pv = projected_fcf / ((1 + discount_rate) ** year)
        projected_fcfs.append({
            "year": sorted_fcf[-1]["year"] + year,
            "fcf": round(projected_fcf, 0),
            "present_value": round(pv, 0),
        })

    # Terminal value (Gordon Growth Model)
    terminal_fcf = base_fcf * ((1 + growth_rate) ** projection_years) * (1 + terminal_growth_rate)
    terminal_value = terminal_fcf / (discount_rate - terminal_growth_rate)
    terminal_pv = terminal_value / ((1 + discount_rate) ** projection_years)

    # Sum of present values
    total_pv = sum(f["present_value"] for f in projected_fcfs) + terminal_pv
    intrinsic_per_share = total_pv / shares_outstanding

    return {
        "intrinsic_value_per_share": round(intrinsic_per_share, 2),
        "total_present_value": round(total_pv, 0),
        "terminal_value": round(terminal_value, 0),
        "terminal_present_value": round(terminal_pv, 0),
        "projected_fcfs": projected_fcfs,
        "assumptions": {
            "base_fcf": round(base_fcf, 0),
            "growth_rate": round(growth_rate * 100, 2),
            "discount_rate": round(discount_rate * 100, 2),
            "terminal_growth_rate": round(terminal_growth_rate * 100, 2),
            "projection_years": projection_years,
        },
    }


def regression_projection(
    price_history: list[dict],
    projection_months: int = 12,
) -> dict:
    """Linear regression on historical weekly prices to project future price.

    Args:
        price_history: List of {"date": str, "price": float}.
        projection_months: Months to project forward (default 12).

    Returns:
        Dict with projected price, trend info, and confidence interval.
    """
    if not price_history or len(price_history) < 10:
        return {"error": "Insufficient price history for regression"}

    prices = np.array([p["price"] for p in price_history])
    x = np.arange(len(prices))

    slope, intercept, r_value, p_value, std_err = stats.linregress(x, prices)

    # Project forward (weekly data points, ~4.33 weeks/month)
    future_points = int(projection_months * 4.33)
    projected_x = len(prices) + future_points
    projected_price = intercept + slope * projected_x

    # Confidence interval (95%)
    n = len(prices)
    x_mean = np.mean(x)
    se_forecast = std_err * np.sqrt(1 + 1 / n + (projected_x - x_mean) ** 2 / np.sum((x - x_mean) ** 2))
    ci_95 = 1.96 * se_forecast

    # Trend line for chart
    trend_line = [
        {
            "date": price_history[i]["date"],
            "trend": round(float(intercept + slope * i), 2),
        }
        for i in range(len(prices))
    ]

    current_price = prices[-1]
    expected_return = ((projected_price - current_price) / current_price) * 100

    return {
        "current_price": round(float(current_price), 2),
        "projected_price": round(float(projected_price), 2),
        "price_low": round(float(projected_price - ci_95), 2),
        "price_high": round(float(projected_price + ci_95), 2),
        "expected_return_pct": round(float(expected_return), 2),
        "r_squared": round(float(r_value**2), 4),
        "weekly_slope": round(float(slope), 4),
        "projection_months": projection_months,
        "trend_line": trend_line,
    }


def comparable_company_projection(
    target: dict,
    comparables: list[dict],
) -> dict:
    """Value a stock by comparing it to similar companies' multiples.

    Args:
        target: Dict with target stock data (must include current_price,
                trailing_pe, forward_pe, revenue_growth, market_cap, shares_outstanding).
        comparables: List of dicts with comparable company data.

    Returns:
        Dict with implied values from different multiples.
    """
    if not comparables:
        return {"error": "No comparable companies found"}

    # Collect multiples from comparables
    pe_ratios = [c["trailing_pe"] for c in comparables if c.get("trailing_pe")]
    fwd_pe_ratios = [c["forward_pe"] for c in comparables if c.get("forward_pe")]

    results = {}
    shares = target.get("shares_outstanding", 0)
    if not shares:
        return {"error": "Missing shares outstanding for target"}

    current_price = target.get("current_price", 0)

    # PE-based valuation
    if pe_ratios and target.get("trailing_pe"):
        median_pe = float(np.median(pe_ratios))
        # EPS = price / PE
        target_eps = current_price / target["trailing_pe"] if target["trailing_pe"] else 0
        if target_eps > 0:
            implied_price = target_eps * median_pe
            results["pe_valuation"] = {
                "median_peer_pe": round(median_pe, 2),
                "target_eps": round(target_eps, 2),
                "implied_price": round(float(implied_price), 2),
                "upside_pct": round(float((implied_price - current_price) / current_price * 100), 2),
            }

    # Forward PE-based valuation
    if fwd_pe_ratios and target.get("forward_pe"):
        median_fwd_pe = float(np.median(fwd_pe_ratios))
        target_fwd_eps = current_price / target["forward_pe"] if target["forward_pe"] else 0
        if target_fwd_eps > 0:
            implied_price = target_fwd_eps * median_fwd_pe
            results["forward_pe_valuation"] = {
                "median_peer_forward_pe": round(median_fwd_pe, 2),
                "target_forward_eps": round(target_fwd_eps, 2),
                "implied_price": round(float(implied_price), 2),
                "upside_pct": round(float((implied_price - current_price) / current_price * 100), 2),
            }

    if not results:
        return {"error": "Could not compute comparable valuations (missing multiples)"}

    # Summary
    implied_prices = []
    for v in results.values():
        if isinstance(v, dict) and "implied_price" in v:
            implied_prices.append(v["implied_price"])

    avg_implied = np.mean(implied_prices) if implied_prices else current_price
    results["summary"] = {
        "current_price": round(float(current_price), 2),
        "average_implied_price": round(float(avg_implied), 2),
        "upside_pct": round(float((avg_implied - current_price) / current_price * 100), 2),
        "num_comparables": len(comparables),
    }

    results["comparables"] = comparables

    return results
