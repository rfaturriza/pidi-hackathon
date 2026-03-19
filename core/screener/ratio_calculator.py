"""
AAOIFI Financial Ratio Calculator
Calculates Sharia compliance ratios according to AAOIFI Standard No. 21

Ratios and thresholds per AAOIFI:
1. Debt Ratio: Interest-Bearing Debt / Total Assets < 33%
2. Interest Income Ratio: Interest Income / Total Revenue < 5%
3. Receivables Ratio: Accounts Receivable / Total Assets < 49%
4. Liquid Assets Ratio: (Cash + Receivables) / Total Assets < 67%
"""

from typing import Dict, Optional
from dataclasses import dataclass
from enum import Enum


class RatioStatus(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    INSUFFICIENT_DATA = "insufficient_data"


@dataclass
class FinancialData:
    """Financial data required for ratio calculations"""
    total_debt: float          # Interest-bearing debt
    total_assets: float        # Total assets (AAOIFI denominator)
    cash: float                # Cash and cash equivalents
    accounts_receivable: float # Net accounts receivable
    total_revenue: float       # Total revenue
    interest_income: float     # Interest income
    non_compliant_income: float  # Other non-halal income
    market_cap: float          # Market cap (metadata only, NOT used in AAOIFI ratios)

    @classmethod
    def from_dict(cls, data: Dict) -> 'FinancialData':
        """Create FinancialData from dictionary"""
        return cls(
            total_debt=data.get('total_debt', 0),
            total_assets=data.get('total_assets', 0),
            cash=data.get('cash', 0),
            accounts_receivable=data.get('accounts_receivable', 0),
            total_revenue=data.get('total_revenue', 0),
            interest_income=data.get('interest_income', 0),
            non_compliant_income=data.get('non_compliant_income', 0),
            market_cap=data.get('market_cap', 0),
        )


class AAOIFIRatioCalculator:
    """
    Calculates financial ratios according to AAOIFI Sharia Standard No. 21.

    All balance-sheet ratios use Total Assets as the denominator,
    per AAOIFI standard (NOT Market Cap).
    """

    # AAOIFI Standard Thresholds
    DEBT_THRESHOLD = 0.33              # 33%
    INTEREST_INCOME_THRESHOLD = 0.05   # 5%
    RECEIVABLES_THRESHOLD = 0.49       # 49%
    LIQUID_ASSETS_THRESHOLD = 0.67     # 67%

    @classmethod
    def calculate_debt_ratio(cls, financial_data: FinancialData) -> Dict:
        """
        Debt Ratio: Interest-Bearing Debt / Total Assets
        Must be < 33% for compliance (AAOIFI Standard No. 21)
        """
        if financial_data.total_assets <= 0:
            return {
                "ratio": None,
                "percentage": None,
                "status": RatioStatus.INSUFFICIENT_DATA,
                "threshold": cls.DEBT_THRESHOLD,
                "threshold_percentage": cls.DEBT_THRESHOLD * 100,
                "message": "Insufficient total assets data"
            }

        ratio = financial_data.total_debt / financial_data.total_assets
        percentage = ratio * 100

        return {
            "ratio": round(ratio, 4),
            "percentage": round(percentage, 2),
            "status": RatioStatus.PASS if ratio < cls.DEBT_THRESHOLD else RatioStatus.FAIL,
            "threshold": cls.DEBT_THRESHOLD,
            "threshold_percentage": cls.DEBT_THRESHOLD * 100,
            "message": f"Debt ratio is {percentage:.2f}% (threshold: {cls.DEBT_THRESHOLD * 100}%)"
        }

    @classmethod
    def calculate_interest_income_ratio(cls, financial_data: FinancialData) -> Dict:
        """
        Interest Income Ratio: Interest Income / Total Revenue
        Must be < 5% for compliance (AAOIFI Standard No. 21)
        """
        if financial_data.total_revenue <= 0:
            return {
                "ratio": None,
                "percentage": None,
                "status": RatioStatus.INSUFFICIENT_DATA,
                "threshold": cls.INTEREST_INCOME_THRESHOLD,
                "threshold_percentage": cls.INTEREST_INCOME_THRESHOLD * 100,
                "message": "Insufficient revenue data"
            }

        ratio = financial_data.interest_income / financial_data.total_revenue
        percentage = ratio * 100

        return {
            "ratio": round(ratio, 4),
            "percentage": round(percentage, 2),
            "status": RatioStatus.PASS if ratio < cls.INTEREST_INCOME_THRESHOLD else RatioStatus.FAIL,
            "threshold": cls.INTEREST_INCOME_THRESHOLD,
            "threshold_percentage": cls.INTEREST_INCOME_THRESHOLD * 100,
            "message": f"Interest income ratio is {percentage:.2f}% (threshold: {cls.INTEREST_INCOME_THRESHOLD * 100}%)"
        }

    @classmethod
    def calculate_receivables_ratio(cls, financial_data: FinancialData) -> Dict:
        """
        Receivables Ratio: Accounts Receivable / Total Assets
        Must be < 49% for compliance (AAOIFI Standard No. 21)
        """
        if financial_data.total_assets <= 0:
            return {
                "ratio": None,
                "percentage": None,
                "status": RatioStatus.INSUFFICIENT_DATA,
                "threshold": cls.RECEIVABLES_THRESHOLD,
                "threshold_percentage": cls.RECEIVABLES_THRESHOLD * 100,
                "message": "Insufficient total assets data"
            }

        ratio = financial_data.accounts_receivable / financial_data.total_assets
        percentage = ratio * 100

        return {
            "ratio": round(ratio, 4),
            "percentage": round(percentage, 2),
            "status": RatioStatus.PASS if ratio < cls.RECEIVABLES_THRESHOLD else RatioStatus.FAIL,
            "threshold": cls.RECEIVABLES_THRESHOLD,
            "threshold_percentage": cls.RECEIVABLES_THRESHOLD * 100,
            "message": f"Receivables ratio is {percentage:.2f}% (threshold: {cls.RECEIVABLES_THRESHOLD * 100}%)"
        }

    @classmethod
    def calculate_liquid_assets_ratio(cls, financial_data: FinancialData) -> Dict:
        """
        Liquid Assets Ratio: (Cash + Receivables) / Total Assets
        Must be < 67% for compliance (AAOIFI Standard No. 21)
        """
        if financial_data.total_assets <= 0:
            return {
                "ratio": None,
                "percentage": None,
                "status": RatioStatus.INSUFFICIENT_DATA,
                "threshold": cls.LIQUID_ASSETS_THRESHOLD,
                "threshold_percentage": cls.LIQUID_ASSETS_THRESHOLD * 100,
                "message": "Insufficient total assets data"
            }

        liquid_assets = financial_data.cash + financial_data.accounts_receivable
        ratio = liquid_assets / financial_data.total_assets
        percentage = ratio * 100

        return {
            "ratio": round(ratio, 4),
            "percentage": round(percentage, 2),
            "status": RatioStatus.PASS if ratio < cls.LIQUID_ASSETS_THRESHOLD else RatioStatus.FAIL,
            "threshold": cls.LIQUID_ASSETS_THRESHOLD,
            "threshold_percentage": cls.LIQUID_ASSETS_THRESHOLD * 100,
            "message": f"Liquid assets ratio is {percentage:.2f}% (threshold: {cls.LIQUID_ASSETS_THRESHOLD * 100}%)"
        }

    @classmethod
    def calculate_all_ratios(cls, financial_data: FinancialData) -> Dict:
        """
        Calculate all AAOIFI ratios and determine overall compliance.

        Returns:
            Dict containing all ratio calculations and overall status
        """
        debt_ratio = cls.calculate_debt_ratio(financial_data)
        interest_income_ratio = cls.calculate_interest_income_ratio(financial_data)
        receivables_ratio = cls.calculate_receivables_ratio(financial_data)
        liquid_assets_ratio = cls.calculate_liquid_assets_ratio(financial_data)

        ratios = {
            "debt_ratio": debt_ratio,
            "interest_income_ratio": interest_income_ratio,
            "receivables_ratio": receivables_ratio,
            "liquid_assets_ratio": liquid_assets_ratio,
        }

        all_statuses = [r["status"] for r in ratios.values()]
        failed_ratios = [name for name, data in ratios.items() if data["status"] == RatioStatus.FAIL]
        insufficient_data = [name for name, data in ratios.items() if data["status"] == RatioStatus.INSUFFICIENT_DATA]

        if RatioStatus.FAIL in all_statuses:
            overall_status = "non_compliant"
            summary = f"Failed {len(failed_ratios)} ratio(s): {', '.join(failed_ratios)}"
        elif RatioStatus.INSUFFICIENT_DATA in all_statuses:
            overall_status = "insufficient_data"
            summary = f"Insufficient data for {len(insufficient_data)} ratio(s)"
        else:
            overall_status = "compliant"
            summary = "All financial ratios pass AAOIFI Standard No. 21 thresholds"

        return {
            "ratios": ratios,
            "overall_status": overall_status,
            "summary": summary,
            "failed_ratios": failed_ratios,
            "insufficient_data": insufficient_data
        }


def calculate_ratios(financial_data: Dict) -> Dict:
    """
    Main function to calculate AAOIFI ratios.

    Args:
        financial_data: Dictionary containing financial metrics

    Returns:
        Dict with all ratio calculations
    """
    data = FinancialData.from_dict(financial_data)
    return AAOIFIRatioCalculator.calculate_all_ratios(data)
