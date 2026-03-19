"""
Screening Orchestrator
Central coordinator for the Sharia compliance screening pipeline.
Calls Layer 1 → Layer 2 → OJK Validation → Confidence Scoring → Result.
"""

from typing import Dict, Optional
import logging

from core.data.idx_fetcher import fetch_stock_data
from core.data.ojk_validator import validate_issi
from core.data.cache import get_cache
from core.screener.business_activity import screen_business_activity
from core.screener.ratio_calculator import calculate_ratios
from core.screener.purification import calculate_purification
from core.screener.result_builder import build_result

logger = logging.getLogger(__name__)


class ScreeningOrchestrator:
    """
    Central orchestrator for the Sharia compliance screening pipeline.

    Flow:
    1. Cache check
    2. Fetch financial data from IDX (yfinance .JK)
    3. Layer 1 — Business activity screening (sector exclusion)
    4. Layer 2 — AAOIFI ratio calculation (skip if L1 hard-fails)
    5. OJK hybrid validation (ISSI / JII / JII70)
    6. Confidence scoring
    7. Result aggregation + caching
    """

    @staticmethod
    def screen(ticker: str, use_cache: bool = True) -> Dict:
        """
        Run the full screening pipeline for a single stock.

        Args:
            ticker: Stock ticker (e.g. 'BBCA' or 'BBCA.JK')
            use_cache: Whether to check/store in cache

        Returns:
            Complete screening result dict
        """
        ticker = ticker.upper().strip().replace('.JK', '')
        logger.info(f"Orchestrator: screening {ticker}")

        # 1. Cache check
        cache = get_cache()
        if use_cache:
            cached = cache.get_screening_result(ticker)
            if cached:
                logger.info(f"Cache HIT for {ticker}")
                return {"success": True, "data": cached, "cached": True}

        # 2. Fetch financial data
        stock_data = fetch_stock_data(ticker)
        if not stock_data.get("success"):
            return {
                "success": False,
                "error": f"Stock {ticker} not found or data unavailable: {stock_data.get('error')}"
            }

        company_name = stock_data.get("company_name", ticker)
        sector = stock_data.get("sector", "Unknown")
        industry = stock_data.get("industry", "Unknown")
        business_summary = stock_data.get("business_summary", "")

        # 3. Layer 1 — Business Activity Screening
        logger.info(f"Layer 1: business activity for {ticker}")
        business_result = screen_business_activity(
            sector=sector,
            industry=industry,
            business_description=business_summary,
        )

        # 4. Layer 2 — AAOIFI Ratio Calculation
        # Tech doc: skip L2 if L1 is hard NON_COMPLIANT (sector-level fail)
        if business_result.get("overall_status") == "non_compliant":
            logger.info(f"Layer 1 FAIL for {ticker} — skipping Layer 2")
            ratio_result = {
                "ratios": {},
                "overall_status": "skipped",
                "summary": "Ratio calculation skipped — business activity is non-compliant",
                "failed_ratios": [],
                "insufficient_data": [],
            }
        else:
            logger.info(f"Layer 2: AAOIFI ratios for {ticker}")
            ratio_result = calculate_ratios(stock_data)

        # 5. Purification calculation
        logger.info(f"Purification calc for {ticker}")
        purification_result = calculate_purification(stock_data)

        # 6. OJK Validation
        logger.info(f"OJK validation for {ticker}")
        ojk_status = validate_issi(ticker)

        # 7. Build result (includes compliance decision)
        result = build_result(
            ticker=ticker,
            company_name=company_name,
            business_activity_result=business_result,
            ratio_result=ratio_result,
            purification_result=purification_result,
            ojk_issi_status=ojk_status,
            metadata={
                "sector": sector,
                "industry": industry,
                "market_cap": stock_data.get("market_cap"),
                "current_price": stock_data.get("current_price"),
                "currency": stock_data.get("currency", "IDR"),
            },
        )

        # 8. Confidence scoring
        confidence = ScreeningOrchestrator._calculate_confidence(
            result["compliance_decision"], ojk_status, ratio_result
        )
        result["confidence"] = confidence

        # 9. Cache
        cache.cache_screening_result(ticker, result)

        logger.info(
            f"Screened {ticker}: {result['compliance_decision']} "
            f"(confidence {confidence})"
        )

        return {"success": True, "data": result, "cached": False}

    @staticmethod
    def _calculate_confidence(
        decision: str,
        ojk_status: Optional[Dict],
        ratio_result: Dict,
    ) -> float:
        """
        Calculate confidence score for the screening result.

        Per tech doc:
        - 0.97 if COMPLIANT + OJK listed
        - 0.85 if COMPLIANT but OJK status unknown
        - 0.78 if COMPLIANT but NOT OJK listed
        - 0.90 if NON_COMPLIANT (high certainty from hard fail)
        - 0.65 if DOUBTFUL
        - 0.40 if INSUFFICIENT_DATA
        """
        ojk_listed = ojk_status.get("is_listed") if ojk_status else None

        if decision == "compliant":
            if ojk_listed is True:
                return 0.97
            elif ojk_listed is None:
                return 0.85
            else:
                return 0.78
        elif decision == "non_compliant":
            return 0.90
        elif decision == "doubtful":
            return 0.65
        else:  # insufficient_data
            return 0.40


def screen_stock(ticker: str, use_cache: bool = True) -> Dict:
    """Convenience function wrapping the orchestrator."""
    return ScreeningOrchestrator.screen(ticker, use_cache)
