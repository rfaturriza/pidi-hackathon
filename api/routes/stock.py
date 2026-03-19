"""
Stock Data Endpoints — /api/v1/stock
Financial history, price data, etc.
"""

from fastapi import APIRouter, HTTPException, Query
import yfinance as yf
import logging
import asyncio

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{ticker}/history")
async def get_stock_history(
    ticker: str,
    periods: int = Query(4, ge=1, le=12, description="Number of annual periods"),
):
    """
    Get historical financial data for a stock (last N annual periods).

    Returns key balance-sheet & income-statement figures used in
    the AAOIFI screening over the requested number of years.
    """
    try:
        ticker_raw = ticker.upper().strip().replace(".JK", "")
        yf_ticker = f"{ticker_raw}.JK"

        def _fetch():
            stock = yf.Ticker(yf_ticker)
            return stock.info or {}, stock.balance_sheet, stock.income_stmt

        info, bs, inc = await asyncio.to_thread(_fetch)

        company_name = info.get("longName", info.get("shortName", ticker_raw))

        # Annual financials
        if bs is None or bs.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No financial data available for {ticker_raw}",
            )

        # Take up to `periods` columns
        bs_cols = list(bs.columns[:periods])
        inc_cols = list(inc.columns[:periods]) if inc is not None and not inc.empty else []

        history = []
        for i, col in enumerate(bs_cols):
            period_label = col.strftime("%Y") if hasattr(col, "strftime") else str(col)

            total_assets = _safe(bs, "Total Assets", col)
            total_debt = _safe(bs, "Total Debt", col)
            cash = _safe(bs, "Cash And Cash Equivalents", col)
            receivables = _safe(bs, "Net Receivables", col) or _safe(bs, "Receivables", col)

            total_revenue = None
            interest_income = None
            if i < len(inc_cols):
                total_revenue = _safe(inc, "Total Revenue", inc_cols[i])
                interest_income = _safe(inc, "Interest Income", inc_cols[i])

            history.append({
                "period": period_label,
                "total_assets": total_assets,
                "total_debt": total_debt,
                "cash": cash,
                "receivables": receivables,
                "total_revenue": total_revenue,
                "interest_income": interest_income,
            })

        return {
            "success": True,
            "ticker": ticker_raw,
            "company_name": company_name,
            "periods": len(history),
            "history": history,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching history for {ticker}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error fetching stock history: {e}")


def _safe(df, row_label: str, col):
    """Safely extract a numeric value from a DataFrame cell."""
    try:
        if row_label in df.index:
            val = df.loc[row_label, col]
            if val is not None and str(val) not in ("nan", "NaN", ""):
                return float(val)
    except Exception:
        pass
    return None
