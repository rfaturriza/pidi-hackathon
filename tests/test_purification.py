"""
Test Income Purification
"""

import pytest
from core.screener.purification import (
    calculate_purification,
    calculate_dividend_purification,
    PurificationCalculator
)


def test_no_purification_needed():
    """Test when no purification is needed"""
    financial_data = {
        "total_revenue": 1_000_000_000,
        "interest_income": 0,
        "non_compliant_income": 0
    }
    
    result = calculate_purification(financial_data)
    
    assert result["purification_percentage"] == 0
    assert result["requires_purification"] is False


def test_purification_required():
    """Test when purification is required"""
    financial_data = {
        "total_revenue": 1_000_000_000,
        "interest_income": 30_000_000,  # 3%
        "non_compliant_income": 10_000_000  # 1%
    }
    
    result = calculate_purification(financial_data)
    
    # Total non-compliant: 4%
    assert result["purification_percentage"] == 4.0
    assert result["requires_purification"] is True
    assert result["total_non_compliant"] == 40_000_000


def test_dividend_purification():
    """Test dividend purification calculation"""
    dividend_received = 1_000_000  # Rp 1 million
    purification_percentage = 3.5
    
    result = calculate_dividend_purification(
        dividend_received,
        purification_percentage
    )
    
    assert result["amount_to_purify"] == 35_000  # 3.5% of 1M
    assert result["amount_to_keep"] == 965_000
    assert result["requires_purification"] is True


def test_dividend_no_purification():
    """Test dividend with no purification needed"""
    result = calculate_dividend_purification(
        1_000_000,
        0
    )
    
    assert result["amount_to_purify"] == 0
    assert result["amount_to_keep"] == 1_000_000
    assert result["requires_purification"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
