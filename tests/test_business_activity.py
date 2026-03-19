"""
Test Business Activity Screening
"""

import pytest
from core.screener.business_activity import (
    screen_business_activity,
    SectorExclusion,
    ComplianceStatus
)


def test_compliant_sector():
    """Test screening for compliant sector"""
    result = screen_business_activity(
        sector="Technology",
        industry="Software"
    )
    
    assert result["overall_status"] == ComplianceStatus.COMPLIANT
    assert result["sector_check"]["status"] == ComplianceStatus.COMPLIANT


def test_non_compliant_banking():
    """Test screening for banking sector"""
    result = screen_business_activity(
        sector="Financial Services",
        industry="Banks"
    )
    
    assert result["overall_status"] == ComplianceStatus.NON_COMPLIANT
    assert "bank" in result["sector_check"]["reason"].lower()


def test_non_compliant_tobacco():
    """Test screening for tobacco sector"""
    result = screen_business_activity(
        sector="Consumer Goods",
        industry="Tobacco"
    )
    
    assert result["overall_status"] == ComplianceStatus.NON_COMPLIANT


def test_business_description_with_keywords():
    """Test business description screening with prohibited keywords"""
    result = screen_business_activity(
        sector="Diversified",
        industry="Conglomerate",
        business_description="Company operates banks and insurance businesses"
    )
    
    assert result["description_check"]["status"] in [
        ComplianceStatus.DOUBTFUL,
        ComplianceStatus.NON_COMPLIANT
    ]


def test_clean_business_description():
    """Test business description without prohibited keywords"""
    result = screen_business_activity(
        sector="Technology",
        industry="Software",
        business_description="Company develops cloud computing solutions for enterprises"
    )
    
    assert result["description_check"]["status"] == ComplianceStatus.COMPLIANT


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
