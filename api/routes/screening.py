"""
Stock Screening Endpoints — /api/v1/screen
"""

import asyncio

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
import logging

from core.screener.orchestrator import screen_stock as orchestrator_screen
from core.ai.claude_agent import explain_result

logger = logging.getLogger(__name__)
router = APIRouter()


class ScreeningResponse(BaseModel):
    """Response model for screening"""
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None
    cached: Optional[bool] = None


@router.get("/{ticker}", response_model=ScreeningResponse)
async def screen_stock(
    ticker: str,
    use_cache: bool = Query(True, description="Whether to use cached results"),
    include_ai: bool = Query(True, description="Include AI explanation in result"),
):
    """
    Full Sharia compliance screening for a single stock.

    Args:
        ticker: Stock ticker symbol (e.g. 'BBCA' or 'BBCA.JK')
        use_cache: Whether to use cached results (default: True)
        include_ai: Whether to include AI explanation (default: True)

    Returns:
        Comprehensive AAOIFI Sharia compliance screening result
    """
    try:
        ticker = ticker.upper().strip()
        logger.info(f"Screening stock: {ticker}")

        # Run synchronous yfinance calls in a thread to avoid
        # blocking the event loop and causing request-session conflicts.
        result = await asyncio.to_thread(orchestrator_screen, ticker, use_cache)

        if not result.get("success"):
            raise HTTPException(
                status_code=404,
                detail=result.get("error", f"Stock {ticker} not found"),
            )

        data = result["data"]

        # Optionally embed AI explanation
        if include_ai and not data.get("ai_explanation"):
            try:
                ai_result = await asyncio.to_thread(explain_result, data)
                if ai_result.get("success"):
                    data["ai_explanation"] = ai_result.get("explanation")
            except Exception as e:
                logger.warning(f"AI explanation failed for {ticker}: {e}")
                data["ai_explanation"] = None

        return ScreeningResponse(
            success=True,
            data=data,
            cached=result.get("cached", False),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error screening {ticker}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error screening stock: {str(e)}")


@router.get("/{ticker}/summary")
async def quick_screen(ticker: str):
    """
    Quick screening — lightweight status only.

    Returns:
        Ticker, company name, compliance decision, summary, purification %
    """
    try:
        result = await asyncio.to_thread(orchestrator_screen, ticker, True)

        if not result.get("success"):
            raise HTTPException(status_code=404, detail=result.get("error"))

        data = result["data"]

        return {
            "success": True,
            "ticker": data["ticker"],
            "company_name": data["company_name"],
            "compliance_decision": data["compliance_decision"],
            "confidence": data.get("confidence"),
            "summary": data["summary"],
            "purification_percentage": data["income_purification"]["percentage"],
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in quick screen for {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
