"""Stock screening and scoring engine.

Combines qualitative (user-assessed, Yes/No) criteria with quantitative
(API-fetched, numeric) criteria to produce a composite score for each stock.
"""

from config import QUALITATIVE_CRITERIA, QUANTITATIVE_CRITERIA
from data_fetcher import get_quantitative_metrics


def get_screening_template() -> dict:
    """Return the full screening template with all criteria."""
    return {
        "qualitative": [
            {
                **c,
                "value": None,  # Will be True/False once user fills it in
            }
            for c in QUALITATIVE_CRITERIA
        ],
        "quantitative": [
            {
                **c,
                "value": None,  # Will be populated from API or user input
            }
            for c in QUANTITATIVE_CRITERIA
        ],
    }


def score_stock(ticker: str, qualitative_answers: dict) -> dict:
    """Score a stock based on qualitative answers and quantitative data.

    Args:
        ticker: Stock ticker symbol.
        qualitative_answers: Dict mapping criterion id -> bool (True=Yes, False=No).

    Returns:
        Dict with qualitative_score, quantitative_score, total_score, and details.
    """
    # --- Qualitative scoring (each Yes = 1 point) ---
    qual_details = []
    qual_score = 0
    qual_max = len(QUALITATIVE_CRITERIA)

    for criterion in QUALITATIVE_CRITERIA:
        answer = qualitative_answers.get(criterion["id"], False)
        points = 1 if answer else 0
        qual_score += points
        qual_details.append({
            "id": criterion["id"],
            "name": criterion["name"],
            "answer": answer,
            "points": points,
        })

    # --- Quantitative scoring ---
    metrics = get_quantitative_metrics(ticker)
    quant_details = []
    quant_score = 0
    quant_max = len(QUANTITATIVE_CRITERIA)

    for criterion in QUANTITATIVE_CRITERIA:
        cid = criterion["id"]
        value = metrics.get(cid)
        threshold = criterion["threshold"]
        higher_is_better = criterion["higher_is_better"]

        points = 0
        if value is not None:
            if higher_is_better:
                points = 1 if value >= threshold else 0
            else:
                points = 1 if value <= threshold else 0

        quant_score += points
        quant_details.append({
            "id": cid,
            "name": criterion["name"],
            "value": value,
            "threshold": threshold,
            "higher_is_better": higher_is_better,
            "unit": criterion["unit"],
            "points": points,
        })

    total_max = qual_max + quant_max
    total_score = qual_score + quant_score

    return {
        "ticker": ticker.upper(),
        "qualitative_score": qual_score,
        "qualitative_max": qual_max,
        "quantitative_score": quant_score,
        "quantitative_max": quant_max,
        "total_score": total_score,
        "total_max": total_max,
        "percentage": round((total_score / total_max) * 100, 1) if total_max > 0 else 0,
        "qualitative_details": qual_details,
        "quantitative_details": quant_details,
        "metrics": metrics,
    }


def rank_stocks(scored_stocks: list[dict]) -> list[dict]:
    """Sort scored stocks by total score descending."""
    return sorted(scored_stocks, key=lambda s: s["total_score"], reverse=True)
