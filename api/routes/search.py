"""
Stock Search Endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
import logging

from core.data.idx_fetcher import search_stocks as search_idx_stocks
from core.data.ojk_validator import get_issi_stocks
from core.data.cache import get_cache

logger = logging.getLogger(__name__)
router = APIRouter()


class SearchResponse(BaseModel):
    """Response model for search"""
    success: bool
    query: str
    results: List[dict]
    count: int


@router.get("", response_model=SearchResponse)
async def search_stocks(
    q: str = Query(..., description="Search query (ticker or company name)"),
    limit: int = Query(10, ge=1, le=100, description="Maximum results"),
    use_cache: bool = Query(True, description="Use cached results")
):
    """
    Search for Indonesian stocks by ticker or company name
    
    Args:
        q: Search query
        limit: Maximum number of results (1-100)
        use_cache: Whether to use cached results
        
    Returns:
        List of matching stocks
    """
    try:
        if not q or len(q.strip()) < 2:
            raise HTTPException(
                status_code=400,
                detail="Search query must be at least 2 characters"
            )
        
        logger.info(f"Searching stocks with query: {q}")
        
        # Check cache
        cache = get_cache()
        if use_cache:
            cached_results = cache.get_search_results(q)
            if cached_results is not None:
                logger.info(f"Returning cached search results for: {q}")
                return SearchResponse(
                    success=True,
                    query=q,
                    results=cached_results[:limit],
                    count=len(cached_results[:limit])
                )
        
        # Perform search
        results = search_idx_stocks(q, limit=limit)
        
        # Cache results
        cache.cache_search_results(q, results)
        
        logger.info(f"Found {len(results)} results for: {q}")
        
        return SearchResponse(
            success=True,
            query=q,
            results=results,
            count=len(results)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching stocks: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error searching stocks: {str(e)}"
        )


@router.get("/issi")
async def get_ojk_issi_list(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=500, description="Page size")
):
    """
    Get OJK ISSI (Indeks Saham Syariah Indonesia) list
    
    Args:
        page: Page number (starts at 1)
        page_size: Number of stocks per page
        
    Returns:
        Paginated list of ISSI stocks
    """
    try:
        # Get all ISSI stocks
        all_stocks = get_issi_stocks()
        total = len(all_stocks)
        
        # Calculate pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        # Get page
        page_stocks = all_stocks[start_idx:end_idx]
        
        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "stocks": page_stocks
        }
        
    except Exception as e:
        logger.error(f"Error getting ISSI list: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/issi/{ticker}")
async def check_issi_status(ticker: str):
    """
    Check if a specific stock is in OJK ISSI list
    
    Args:
        ticker: Stock ticker
        
    Returns:
        ISSI status for the stock
    """
    try:
        from core.data.ojk_validator import validate_issi
        
        result = validate_issi(ticker)
        
        return {
            "success": True,
            "ticker": ticker,
            "is_in_issi": result.get("is_listed"),
            "message": result.get("message"),
            "details": result.get("details")
        }
        
    except Exception as e:
        logger.error(f"Error checking ISSI status for {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
