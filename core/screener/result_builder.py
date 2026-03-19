"""
Screening Result Builder
Combines all screening components into final compliance result
"""

from typing import Dict, Optional
from datetime import datetime
from enum import Enum


class ComplianceDecision(str, Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    DOUBTFUL = "doubtful"
    INSUFFICIENT_DATA = "insufficient_data"


class ResultBuilder:
    """Builds comprehensive screening results"""
    
    @staticmethod
    def build_screening_result(
        ticker: str,
        company_name: str,
        business_activity_result: Dict,
        ratio_result: Dict,
        purification_result: Dict,
        ojk_issi_status: Optional[Dict] = None,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Build comprehensive screening result
        
        Args:
            ticker: Stock ticker symbol
            company_name: Company name
            business_activity_result: Result from business activity screening
            ratio_result: Result from ratio calculations
            purification_result: Result from purification calculation
            ojk_issi_status: Optional OJK ISSI list validation result
            metadata: Optional additional metadata
            
        Returns:
            Complete screening result
        """
        # Determine overall compliance decision
        decision = ResultBuilder._determine_compliance_decision(
            business_activity_result,
            ratio_result,
            ojk_issi_status
        )
        
        # Build result structure
        result = {
            "ticker": ticker,
            "company_name": company_name,
            "screening_date": datetime.utcnow().isoformat(),
            "compliance_decision": decision,
            "summary": ResultBuilder._generate_summary(
                decision,
                business_activity_result,
                ratio_result,
                purification_result
            ),
            
            # Detailed results
            "business_activity": {
                "status": business_activity_result.get("overall_status"),
                "summary": business_activity_result.get("summary"),
                "sector_check": business_activity_result.get("sector_check"),
                "description_check": business_activity_result.get("description_check")
            },
            
            "financial_ratios": {
                "status": ratio_result.get("overall_status"),
                "summary": ratio_result.get("summary"),
                "ratios": ratio_result.get("ratios"),
                "failed_ratios": ratio_result.get("failed_ratios", []),
                "insufficient_data": ratio_result.get("insufficient_data", [])
            },
            
            "income_purification": {
                "requires_purification": purification_result.get("requires_purification", False),
                "percentage": purification_result.get("purification_percentage"),
                "message": purification_result.get("message"),
                "details": {
                    "total_revenue": purification_result.get("total_revenue"),
                    "total_non_compliant": purification_result.get("total_non_compliant"),
                    "interest_income": purification_result.get("interest_income"),
                    "other_non_compliant": purification_result.get("other_non_compliant")
                }
            },
            
            "ojk_issi_validation": ojk_issi_status or {
                "is_listed": None,
                "message": "OJK ISSI validation not performed"
            },
            
            "recommendations": ResultBuilder._generate_recommendations(
                decision,
                business_activity_result,
                ratio_result,
                purification_result
            ),
            
            "metadata": metadata or {}
        }
        
        return result
    
    @staticmethod
    def _determine_compliance_decision(
        business_activity_result: Dict,
        ratio_result: Dict,
        ojk_issi_status: Optional[Dict]
    ) -> ComplianceDecision:
        """Determine overall compliance decision"""
        
        business_status = business_activity_result.get("overall_status")
        ratio_status = ratio_result.get("overall_status")
        
        # Non-compliant if business activity is prohibited
        if business_status == "non_compliant":
            return ComplianceDecision.NON_COMPLIANT
        
        # Non-compliant if ratios fail
        if ratio_status == "non_compliant":
            return ComplianceDecision.NON_COMPLIANT
        
        # Doubtful if business activity is questionable
        if business_status == "doubtful":
            return ComplianceDecision.DOUBTFUL
        
        # Insufficient data if ratios missing
        if ratio_status == "insufficient_data":
            return ComplianceDecision.INSUFFICIENT_DATA
        
        # Check OJK ISSI status if available
        if ojk_issi_status and ojk_issi_status.get("is_listed") is False:
            return ComplianceDecision.DOUBTFUL
        
        # Compliant if all checks pass
        return ComplianceDecision.COMPLIANT
    
    @staticmethod
    def _generate_summary(
        decision: ComplianceDecision,
        business_activity_result: Dict,
        ratio_result: Dict,
        purification_result: Dict
    ) -> str:
        """Generate human-readable summary"""
        
        if decision == ComplianceDecision.COMPLIANT:
            purif_text = ""
            if purification_result.get("requires_purification"):
                purif_pct = purification_result.get("purification_percentage", 0)
                purif_text = f" Requires {purif_pct:.2f}% dividend purification."
            
            return f"✓ Sharia Compliant - Passes all screening criteria.{purif_text}"
        
        elif decision == ComplianceDecision.NON_COMPLIANT:
            reasons = []
            
            if business_activity_result.get("overall_status") == "non_compliant":
                reasons.append("prohibited business activity")
            
            if ratio_result.get("overall_status") == "non_compliant":
                failed = ratio_result.get("failed_ratios", [])
                reasons.append(f"failed {len(failed)} financial ratio(s)")
            
            return f"✗ NOT Sharia Compliant - {', '.join(reasons)}"
        
        elif decision == ComplianceDecision.DOUBTFUL:
            return "⚠ Doubtful - Requires further investigation or scholar consultation"
        
        else:
            return "⚠ Insufficient Data - Unable to complete full screening"
    
    @staticmethod
    def _generate_recommendations(
        decision: ComplianceDecision,
        business_activity_result: Dict,
        ratio_result: Dict,
        purification_result: Dict
    ) -> list:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        if decision == ComplianceDecision.COMPLIANT:
            recommendations.append("Stock appears suitable for Sharia-compliant portfolio")
            
            if purification_result.get("requires_purification"):
                recommendations.append(
                    f"Remember to purify {purification_result.get('purification_percentage', 0):.2f}% "
                    "of any dividends received by donating to charity"
                )
        
        elif decision == ComplianceDecision.NON_COMPLIANT:
            recommendations.append("Avoid investing - stock does not meet Sharia compliance criteria")
            
            if business_activity_result.get("overall_status") == "non_compliant":
                recommendations.append(
                    "Company operates in prohibited sector: " +
                    business_activity_result["sector_check"].get("reason", "")
                )
            
            if ratio_result.get("failed_ratios"):
                recommendations.append(
                    f"Failed financial ratios: {', '.join(ratio_result['failed_ratios'])}"
                )
        
        elif decision == ComplianceDecision.DOUBTFUL:
            recommendations.append("Consult with Islamic scholar before investing")
            recommendations.append("Monitor company activities and financial metrics regularly")
        
        else:
            recommendations.append("Gather more financial data before making investment decision")
            recommendations.append("Check company's latest financial reports")
        
        return recommendations


def build_result(
    ticker: str,
    company_name: str,
    business_activity_result: Dict,
    ratio_result: Dict,
    purification_result: Dict,
    ojk_issi_status: Optional[Dict] = None,
    metadata: Optional[Dict] = None
) -> Dict:
    """
    Main function to build screening result
    
    Args:
        ticker: Stock ticker
        company_name: Company name
        business_activity_result: Business activity screening result
        ratio_result: Financial ratios result
        purification_result: Purification calculation result
        ojk_issi_status: Optional OJK ISSI validation
        metadata: Optional metadata
        
    Returns:
        Complete screening result
    """
    return ResultBuilder.build_screening_result(
        ticker=ticker,
        company_name=company_name,
        business_activity_result=business_activity_result,
        ratio_result=ratio_result,
        purification_result=purification_result,
        ojk_issi_status=ojk_issi_status,
        metadata=metadata
    )
