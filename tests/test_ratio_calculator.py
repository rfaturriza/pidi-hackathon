"""
Test AAOIFI Ratio Calculator
"""

import pytest
from core.screener.ratio_calculator import (
    calculate_ratios,
    AAOIFIRatioCalculator,
    FinancialData,
    RatioStatus
)


def test_compliant_ratios():
    """Test compliant financial ratios"""
    financial_data = {
        "total_debt": 100_000_000,
        "market_cap": 1_000_000_000,
        "cash": 50_000_000,
        "interest_bearing_securities": 20_000_000,
        "accounts_receivable": 100_000_000,
        "total_assets": 500_000_000,
        "total_revenue": 300_000_000,
        "interest_income": 5_000_000,
        "non_compliant_income": 0
    }
    
    result = calculate_ratios(financial_data)
    
    # Debt ratio: 10% (compliant)
    assert result["ratios"]["debt_ratio"]["status"] == RatioStatus.PASS
    assert result["ratios"]["debt_ratio"]["percentage"] == 10.0
    
    # Liquid assets: 7% (compliant)
    assert result["ratios"]["liquid_assets_ratio"]["status"] == RatioStatus.PASS
    
    # Overall should be compliant
    assert result["overall_status"] == "compliant"


def test_high_debt_ratio():
    """Test failing debt ratio"""
    financial_data = {
        "total_debt": 400_000_000,  # 40% of market cap
        "market_cap": 1_000_000_000,
        "cash": 50_000_000,
        "interest_bearing_securities": 20_000_000,
        "accounts_receivable": 100_000_000,
        "total_assets": 500_000_000,
        "total_revenue": 300_000_000,
        "interest_income": 5_000_000,
        "non_compliant_income": 0
    }
    
    result = calculate_ratios(financial_data)
    
    assert result["ratios"]["debt_ratio"]["status"] == RatioStatus.FAIL
    assert result["ratios"]["debt_ratio"]["percentage"] == 40.0
    assert result["overall_status"] == "non_compliant"
    assert "debt_ratio" in result["failed_ratios"]


def test_high_non_compliant_income():
    """Test failing non-compliant income ratio"""
    financial_data = {
        "total_debt": 100_000_000,
        "market_cap": 1_000_000_000,
        "cash": 50_000_000,
        "interest_bearing_securities": 20_000_000,
        "accounts_receivable": 100_000_000,
        "total_assets": 500_000_000,
        "total_revenue": 300_000_000,
        "interest_income": 20_000_000,  # 6.67% - exceeds 5% threshold
        "non_compliant_income": 0
    }
    
    result = calculate_ratios(financial_data)
    
    assert result["ratios"]["non_compliant_income_ratio"]["status"] == RatioStatus.FAIL
    assert result["overall_status"] == "non_compliant"


def test_insufficient_data():
    """Test with missing data"""
    financial_data = {
        "total_debt": 100_000_000,
        "market_cap": 0,  # Missing market cap
        "cash": 0,
        "interest_bearing_securities": 0,
        "accounts_receivable": 0,
        "total_assets": 0,
        "total_revenue": 0,
        "interest_income": 0,
        "non_compliant_income": 0
    }
    
    result = calculate_ratios(financial_data)
    
    assert result["ratios"]["debt_ratio"]["status"] == RatioStatus.INSUFFICIENT_DATA
    assert result["overall_status"] == "insufficient_data"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
