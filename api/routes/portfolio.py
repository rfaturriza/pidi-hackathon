"""
Portfolio Screening Endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging
import asyncio

from core.screener.orchestrator import screen_stock as orchestrator_screen

logger = logging.getLogger(__name__)
router = APIRouter()


class PortfolioRequest(BaseModel):
    """Request model for portfolio screening"""
    tickers: List[str]
    use_cache: bool = True


class PortfolioResponse(BaseModel):
    """Response model for portfolio screening"""
    success: bool
    total_stocks: int
    compliant_count: int
    non_compliant_count: int
    doubtful_count: int
    results: List[dict]
    summary: dict


@router.post("/portfolio")
async def screen_portfolio(request: PortfolioRequest):
    """
    Screen multiple stocks in a portfolio
    
    Args:
        request: Portfolio screening request with list of tickers
        
    Returns:
        Screening results for all stocks in portfolio
    """
    try:
        tickers = request.tickers
        
        if not tickers:
            raise HTTPException(status_code=400, detail="No tickers provided")
        
        if len(tickers) > 50:
            raise HTTPException(
                status_code=400,
                detail="Maximum 50 stocks allowed per portfolio screening"
            )
        
        logger.info(f"Screening portfolio with {len(tickers)} stocks")
        
        # Screen all stocks
        results = []
        compliant_count = 0
        non_compliant_count = 0
        doubtful_count = 0
        insufficient_data_count = 0
        errors = []
        
        for ticker in tickers:
            try:
                result = await asyncio.to_thread(orchestrator_screen, ticker, request.use_cache)
                
                if result.get("success"):
                    data = result["data"]
                    results.append(data)
                    
                    # Count by compliance decision
                    decision = data.get("compliance_decision")
                    if decision == "compliant":
                        compliant_count += 1
                    elif decision == "non_compliant":
                        non_compliant_count += 1
                    elif decision == "doubtful":
                        doubtful_count += 1
                    else:
                        insufficient_data_count += 1
                else:
                    errors.append({
                        "ticker": ticker,
                        "error": result.get("error", "Unknown error")
                    })
                    
            except Exception as e:
                logger.error(f"Error screening {ticker}: {str(e)}")
                errors.append({
                    "ticker": ticker,
                    "error": str(e)
                })
        
        # Build summary
        total_screened = len(results)
        compliance_rate = (compliant_count / total_screened * 100) if total_screened > 0 else 0
        
        summary = {
            "total_requested": len(tickers),
            "successfully_screened": total_screened,
            "failed": len(errors),
            "compliance_rate": round(compliance_rate, 2),
            "breakdown": {
                "compliant": compliant_count,
                "non_compliant": non_compliant_count,
                "doubtful": doubtful_count,
                "insufficient_data": insufficient_data_count
            },
            "errors": errors if errors else None
        }
        
        logger.info(f"Portfolio screening complete: {summary}")
        
        return PortfolioResponse(
            success=True,
            total_stocks=total_screened,
            compliant_count=compliant_count,
            non_compliant_count=non_compliant_count,
            doubtful_count=doubtful_count,
            results=results,
            summary=summary
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error screening portfolio: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error screening portfolio: {str(e)}"
        )


@router.post("/portfolio/summary")
async def portfolio_summary(request: PortfolioRequest):
    """
    Get summary of portfolio compliance (quick version)
    
    Args:
        request: Portfolio request with tickers
        
    Returns:
        Quick summary without detailed results
    """
    try:
        # Get full results
        full_result = await screen_portfolio(request)
        
        # Return only summary and simplified results
        simplified_results = []
        for result in full_result.results:
            simplified_results.append({
                "ticker": result["ticker"],
                "company_name": result["company_name"],
                "compliance_decision": result["compliance_decision"],
                "summary": result["summary"]
            })
        
        return {
            "success": True,
            "summary": full_result.summary,
            "stocks": simplified_results
        }
        
    except Exception as e:
        logger.error(f"Error getting portfolio summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
