"""
Income Purification Calculator
Calculates the percentage of income that must be purified (given to charity)
according to Sharia principles
"""

from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class IncomeBreakdown:
    """Breakdown of company income sources"""
    total_revenue: float
    interest_income: float
    non_compliant_income: float  # Other prohibited income
    compliant_revenue: float
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'IncomeBreakdown':
        """Create IncomeBreakdown from dictionary"""
        total_revenue = data.get('total_revenue', 0)
        interest_income = data.get('interest_income', 0)
        non_compliant_income = data.get('non_compliant_income', 0)
        
        compliant_revenue = total_revenue - interest_income - non_compliant_income
        
        return cls(
            total_revenue=total_revenue,
            interest_income=interest_income,
            non_compliant_income=non_compliant_income,
            compliant_revenue=max(0, compliant_revenue)
        )


class PurificationCalculator:
    """
    Calculates income purification percentage
    
    When a company has some non-compliant income (< 5% threshold),
    shareholders must purify their dividends by donating the
    proportionate amount to charity.
    """
    
    @classmethod
    def calculate_purification_percentage(cls, income_breakdown: IncomeBreakdown) -> Dict:
        """
        Calculate the percentage of dividends that must be purified
        
        Args:
            income_breakdown: Company's income breakdown
            
        Returns:
            Dict with purification percentage and details
        """
        if income_breakdown.total_revenue <= 0:
            return {
                "purification_percentage": None,
                "purification_ratio": None,
                "total_non_compliant": 0,
                "requires_purification": False,
                "message": "Insufficient revenue data to calculate purification"
            }
        
        # Total non-compliant income
        total_non_compliant = (
            income_breakdown.interest_income + 
            income_breakdown.non_compliant_income
        )
        
        # Calculate purification percentage
        purification_ratio = total_non_compliant / income_breakdown.total_revenue
        purification_percentage = purification_ratio * 100
        
        requires_purification = purification_percentage > 0
        
        return {
            "purification_percentage": round(purification_percentage, 4),
            "purification_ratio": round(purification_ratio, 6),
            "total_non_compliant": round(total_non_compliant, 2),
            "interest_income": round(income_breakdown.interest_income, 2),
            "other_non_compliant": round(income_breakdown.non_compliant_income, 2),
            "total_revenue": round(income_breakdown.total_revenue, 2),
            "compliant_revenue": round(income_breakdown.compliant_revenue, 2),
            "requires_purification": requires_purification,
            "message": cls._generate_message(purification_percentage, requires_purification)
        }
    
    @classmethod
    def calculate_dividend_purification(
        cls, 
        dividend_received: float,
        purification_percentage: float
    ) -> Dict:
        """
        Calculate the amount of dividend that must be purified
        
        Args:
            dividend_received: Total dividend received by investor
            purification_percentage: Purification percentage from company screening
            
        Returns:
            Dict with purification amount and details
        """
        if purification_percentage is None or purification_percentage <= 0:
            return {
                "dividend_received": dividend_received,
                "amount_to_purify": 0,
                "amount_to_keep": dividend_received,
                "requires_purification": False,
                "message": "No purification required"
            }
        
        amount_to_purify = dividend_received * (purification_percentage / 100)
        amount_to_keep = dividend_received - amount_to_purify
        
        return {
            "dividend_received": round(dividend_received, 2),
            "amount_to_purify": round(amount_to_purify, 2),
            "amount_to_keep": round(amount_to_keep, 2),
            "purification_percentage": purification_percentage,
            "requires_purification": True,
            "message": f"Purify {purification_percentage:.2f}% (Rp {amount_to_purify:,.2f}) of dividend"
        }
    
    @staticmethod
    def _generate_message(percentage: float, requires: bool) -> str:
        """Generate human-readable message about purification"""
        if not requires:
            return "No income purification required (0% non-compliant income)"
        elif percentage < 1:
            return f"Minimal purification required: {percentage:.4f}% of dividends"
        elif percentage < 5:
            return f"Purification required: {percentage:.2f}% of dividends must be donated to charity"
        else:
            return f"WARNING: High purification rate {percentage:.2f}% - may not be Sharia compliant"


def calculate_purification(financial_data: Dict) -> Dict:
    """
    Main function to calculate income purification
    
    Args:
        financial_data: Dictionary containing revenue breakdown
        
    Returns:
        Dict with purification calculations
    """
    income_breakdown = IncomeBreakdown.from_dict(financial_data)
    return PurificationCalculator.calculate_purification_percentage(income_breakdown)


def calculate_dividend_purification(
    dividend_amount: float,
    purification_percentage: float
) -> Dict:
    """
    Calculate purification for received dividends
    
    Args:
        dividend_amount: Amount of dividend received
        purification_percentage: Purification % from company screening
        
    Returns:
        Dict with purification amount
    """
    return PurificationCalculator.calculate_dividend_purification(
        dividend_amount,
        purification_percentage
    )
