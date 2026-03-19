"""
Business Activity Screening - AAOIFI Compliance
Checks if company's business activities are Sharia-compliant.
Loads prohibited sectors / keywords from data/sector_exclusions.json.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ComplianceStatus(str, Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    DOUBTFUL = "doubtful"


def _load_sector_exclusions() -> Dict:
    """Load sector exclusion rules from JSON file."""
    json_path = Path(__file__).parent.parent.parent / "data" / "sector_exclusions.json"
    try:
        if json_path.exists():
            with open(json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            logger.warning(f"sector_exclusions.json not found at {json_path}")
    except Exception as e:
        logger.error(f"Error loading sector_exclusions.json: {e}")
    return {}


_EXCLUSIONS_DATA = _load_sector_exclusions()


def _build_excluded_sectors() -> Dict[str, List[str]]:
    """Build excluded sectors dict from the loaded JSON."""
    categories = _EXCLUSIONS_DATA.get("categories", {})
    result: Dict[str, List[str]] = {}
    for cat_key, cat_val in categories.items():
        if cat_val.get("prohibited", False):
            result[cat_key] = cat_val.get("sectors", [])
    return result


def _build_excluded_keywords() -> List[str]:
    """Build flat list of excluded keywords from the loaded JSON."""
    categories = _EXCLUSIONS_DATA.get("categories", {})
    keywords: List[str] = []
    for cat_val in categories.values():
        if cat_val.get("prohibited", False) or cat_val.get("prohibited_context", False):
            keywords.extend(cat_val.get("keywords", []))
    return list(set(keywords))


class SectorExclusion:
    """Manages Sharia-prohibited business sectors (loaded from sector_exclusions.json)"""

    EXCLUDED_SECTORS = _build_excluded_sectors()
    EXCLUDED_KEYWORDS = _build_excluded_keywords()
    
    @classmethod
    def check_sector(cls, sector: str, industry: str) -> Dict:
        """
        Check if sector/industry is Sharia-compliant
        
        Args:
            sector: Company's sector classification
            industry: Company's industry classification
            
        Returns:
            Dict with compliance status and reason
        """
        sector_lower = sector.lower()
        industry_lower = industry.lower()
        
        # Check against excluded sectors
        for category, sectors in cls.EXCLUDED_SECTORS.items():
            for excluded in sectors:
                if excluded.lower() in sector_lower or excluded.lower() in industry_lower:
                    return {
                        "status": ComplianceStatus.NON_COMPLIANT,
                        "reason": f"Sector '{sector}' / Industry '{industry}' falls under prohibited category: {category}",
                        "category": category
                    }
        
        # Check against keywords
        for keyword in cls.EXCLUDED_KEYWORDS:
            if keyword in sector_lower or keyword in industry_lower:
                return {
                    "status": ComplianceStatus.DOUBTFUL,
                    "reason": f"Sector/Industry contains potentially prohibited keyword: '{keyword}'",
                    "category": "keyword_match"
                }
        
        return {
            "status": ComplianceStatus.COMPLIANT,
            "reason": "Sector and industry appear to be Sharia-compliant",
            "category": None
        }
    
    @classmethod
    def check_business_description(cls, description: str) -> Dict:
        """
        Check business description for non-compliant activities
        
        Args:
            description: Company's business description
            
        Returns:
            Dict with compliance status and detected issues
        """
        if not description:
            return {
                "status": ComplianceStatus.DOUBTFUL,
                "reason": "No business description available for analysis",
                "detected_keywords": []
            }
        
        description_lower = description.lower()
        detected_keywords = []
        
        for keyword in cls.EXCLUDED_KEYWORDS:
            if keyword in description_lower:
                detected_keywords.append(keyword)
        
        if detected_keywords:
            return {
                "status": ComplianceStatus.DOUBTFUL,
                "reason": f"Business description contains potentially prohibited keywords: {', '.join(detected_keywords)}",
                "detected_keywords": detected_keywords
            }
        
        return {
            "status": ComplianceStatus.COMPLIANT,
            "reason": "Business description appears clean",
            "detected_keywords": []
        }


def screen_business_activity(
    sector: str,
    industry: str,
    business_description: Optional[str] = None
) -> Dict:
    """
    Main function to screen business activity for Sharia compliance
    
    Args:
        sector: Company's sector
        industry: Company's industry
        business_description: Optional business description
        
    Returns:
        Dict with overall compliance assessment
    """
    results = {
        "sector_check": SectorExclusion.check_sector(sector, industry),
        "description_check": None,
        "overall_status": None,
        "summary": ""
    }
    
    # Check business description if available
    if business_description:
        results["description_check"] = SectorExclusion.check_business_description(
            business_description
        )
    
    # Determine overall status
    sector_status = results["sector_check"]["status"]
    desc_status = results["description_check"]["status"] if results["description_check"] else None
    
    if sector_status == ComplianceStatus.NON_COMPLIANT:
        results["overall_status"] = ComplianceStatus.NON_COMPLIANT
        results["summary"] = "Company operates in prohibited sector"
    elif desc_status == ComplianceStatus.NON_COMPLIANT:
        results["overall_status"] = ComplianceStatus.NON_COMPLIANT
        results["summary"] = "Business description indicates prohibited activities"
    elif sector_status == ComplianceStatus.DOUBTFUL or desc_status == ComplianceStatus.DOUBTFUL:
        results["overall_status"] = ComplianceStatus.DOUBTFUL
        results["summary"] = "Company requires further investigation for compliance"
    else:
        results["overall_status"] = ComplianceStatus.COMPLIANT
        results["summary"] = "Business activity appears Sharia-compliant"
    
    return results
