"""
IDX Stock Data Fetcher
Fetches stock data from yfinance and IDX API for Indonesian stocks
"""

import yfinance as yf
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


class IDXDataFetcher:
    """Fetches stock data for Indonesian stocks"""
    
    # IDX ticker suffix for yfinance
    IDX_SUFFIX = ".JK"
    
    @classmethod
    def _ensure_idx_ticker(cls, ticker: str) -> str:
        """Ensure ticker has .JK suffix for Indonesian stocks"""
        ticker = ticker.upper().strip()
        if not ticker.endswith(cls.IDX_SUFFIX):
            ticker = f"{ticker}{cls.IDX_SUFFIX}"
        return ticker
    
    @classmethod
    def fetch_stock_info(cls, ticker: str) -> Dict:
        """
        Fetch comprehensive stock information
        
        Args:
            ticker: Stock ticker (e.g., 'BBCA' or 'BBCA.JK')
            
        Returns:
            Dict with stock information
        """
        ticker = cls._ensure_idx_ticker(ticker)
        
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            if not info or 'symbol' not in info:
                return {
                    "success": False,
                    "error": f"Stock {ticker} not found",
                    "ticker": ticker
                }
            
            return {
                "success": True,
                "ticker": ticker,
                "data": info
            }
            
        except Exception as e:
            logger.error(f"Error fetching stock info for {ticker}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "ticker": ticker
            }
    
    @classmethod
    def extract_financial_data(cls, stock_info: Dict) -> Dict:
        """
        Extract financial data needed for Sharia screening
        
        Args:
            stock_info: Stock information from yfinance
            
        Returns:
            Dict with extracted financial metrics
        """
        if not stock_info.get("success"):
            return {
                "success": False,
                "error": stock_info.get("error", "Unknown error")
            }
        
        info = stock_info.get("data", {})
        
        # Extract financial metrics
        financial_data = {
            "success": True,
            
            # Market data
            "market_cap": info.get("marketCap", 0),
            "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
            
            # Balance sheet items
            "total_debt": info.get("totalDebt", 0),
            "total_assets": info.get("totalAssets", 0),
            "cash": info.get("cash", 0),
            "accounts_receivable": info.get("receivables", 0),
            
            # Estimate interest-bearing securities (if available)
            "interest_bearing_securities": info.get("shortTermInvestments", 0),
            
            # Income statement items
            "total_revenue": info.get("totalRevenue", 0),
            "interest_income": info.get("interestIncome", 0),  # May not be available
            "non_compliant_income": 0,  # Manual estimation needed
            
            # Company info
            "company_name": info.get("longName", info.get("shortName", "")),
            "sector": info.get("sector", "Unknown"),
            "industry": info.get("industry", "Unknown"),
            "business_summary": info.get("longBusinessSummary", ""),
            
            # Additional info
            "country": info.get("country", "Indonesia"),
            "currency": info.get("currency", "IDR"),
            "exchange": info.get("exchange", "JKT")
        }
        
        return financial_data
    
    @classmethod
    def fetch_stock_data_for_screening(cls, ticker: str) -> Dict:
        """
        Fetch all data needed for Sharia screening
        
        Args:
            ticker: Stock ticker
            
        Returns:
            Dict with all screening data
        """
        # Fetch stock info
        stock_info = cls.fetch_stock_info(ticker)
        
        if not stock_info.get("success"):
            return stock_info
        
        # Extract financial data
        financial_data = cls.extract_financial_data(stock_info)
        
        return financial_data
    
    @classmethod
    def search_stocks(cls, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for Indonesian stocks by name or ticker
        
        Args:
            query: Search query (company name or ticker)
            limit: Maximum number of results
            
        Returns:
            List of matching stocks
        """
        # This is a simplified implementation
        # In production, you would query an IDX stock database
        
        query = query.upper().strip()
        
        # Common Indonesian blue chip stocks for demo
        idx_stocks = [
            {"ticker": "BBCA", "name": "Bank Central Asia Tbk"},
            {"ticker": "BMRI", "name": "Bank Mandiri Tbk"},
            {"ticker": "BBRI", "name": "Bank Rakyat Indonesia Tbk"},
            {"ticker": "TLKM", "name": "Telkom Indonesia Tbk"},
            {"ticker": "ASII", "name": "Astra International Tbk"},
            {"ticker": "UNVR", "name": "Unilever Indonesia Tbk"},
            {"ticker": "ICBP", "name": "Indofood CBP Sukses Makmur Tbk"},
            {"ticker": "INDF", "name": "Indofood Sukses Makmur Tbk"},
            {"ticker": "KLBF", "name": "Kalbe Farma Tbk"},
            {"ticker": "GGRM", "name": "Gudang Garam Tbk"},  # Tobacco - non-compliant
        ]
        
        # Filter based on query
        results = []
        for stock in idx_stocks:
            if (query in stock["ticker"] or 
                query.lower() in stock["name"].lower()):
                results.append({
                    "ticker": stock["ticker"],
                    "name": stock["name"],
                    "ticker_full": f"{stock['ticker']}.JK"
                })
        
        return results[:limit]


def fetch_stock_data(ticker: str) -> Dict:
    """
    Main function to fetch stock data for screening
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Dict with stock data
    """
    return IDXDataFetcher.fetch_stock_data_for_screening(ticker)


def search_stocks(query: str, limit: int = 10) -> List[Dict]:
    """
    Search for stocks
    
    Args:
        query: Search query
        limit: Maximum results
        
    Returns:
        List of matching stocks
    """
    return IDXDataFetcher.search_stocks(query, limit)
