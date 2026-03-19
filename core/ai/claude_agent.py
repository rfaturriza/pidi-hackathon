"""
Claude AI Agent Integration
Provides AI-powered explanations for screening results
"""

import os
from typing import Dict, Optional, List
import logging
from anthropic import Anthropic

logger = logging.getLogger(__name__)


class ClaudeAgent:
    """
    Claude AI agent for explaining Sharia compliance screening results
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Claude agent
        
        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        
        if not self.api_key:
            logger.warning("ANTHROPIC_API_KEY not found - AI features will be disabled")
            self.client = None
        else:
            self.client = Anthropic(api_key=self.api_key)
    
    def is_available(self) -> bool:
        """Check if Claude AI is available"""
        return self.client is not None
    
    def explain_screening_result(
        self,
        screening_result: Dict,
        question: Optional[str] = None
    ) -> Dict:
        """
        Generate AI explanation for screening result
        
        Args:
            screening_result: Complete screening result
            question: Optional specific question about the result
            
        Returns:
            Dict with AI explanation
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available - ANTHROPIC_API_KEY not configured"
            }
        
        try:
            # Build prompt
            system_prompt = self._build_system_prompt()
            user_prompt = self._build_screening_prompt(screening_result, question)
            
            # Call Claude API
            logger.info("Calling Claude API for screening explanation")
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.7,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            )
            
            explanation = message.content[0].text
            
            logger.info("Successfully generated AI explanation")
            
            return {
                "success": True,
                "explanation": explanation,
                "model": self.model
            }
            
        except Exception as e:
            logger.error(f"Error calling Claude API: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"AI service error: {str(e)}"
            }
    
    def answer_question(
        self,
        question: str,
        context: Optional[Dict] = None
    ) -> Dict:
        """
        Answer general question about Sharia compliance
        
        Args:
            question: User's question
            context: Optional context (e.g., screening result)
            
        Returns:
            Dict with AI answer
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available - ANTHROPIC_API_KEY not configured"
            }
        
        try:
            system_prompt = self._build_system_prompt()
            
            # Build user prompt
            if context:
                user_prompt = f"""Context: {context}

Question: {question}

Please provide a clear, accurate answer based on Sharia compliance principles and the provided context."""
            else:
                user_prompt = f"""Question: {question}

Please provide a clear, accurate answer based on Islamic finance and Sharia compliance principles."""
            
            logger.info(f"Answering question: {question[:50]}...")
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                temperature=0.7,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            )
            
            answer = message.content[0].text
            
            return {
                "success": True,
                "answer": answer,
                "question": question,
                "model": self.model
            }
            
        except Exception as e:
            logger.error(f"Error answering question: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"AI service error: {str(e)}"
            }
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for Claude"""
        from core.ai.prompts import SYSTEM_PROMPT
        return SYSTEM_PROMPT
    
    def _build_screening_prompt(
        self,
        screening_result: Dict,
        question: Optional[str] = None
    ) -> str:
        """Build prompt for screening result explanation"""
        
        ticker = screening_result.get("ticker", "Unknown")
        company_name = screening_result.get("company_name", "Unknown")
        decision = screening_result.get("compliance_decision", "Unknown")
        summary = screening_result.get("summary", "")
        
        # Extract key info
        business_status = screening_result.get("business_activity", {}).get("status")
        ratio_status = screening_result.get("financial_ratios", {}).get("status")
        failed_ratios = screening_result.get("financial_ratios", {}).get("failed_ratios", [])
        purification_pct = screening_result.get("income_purification", {}).get("percentage", 0)
        
        prompt = f"""I have screened the stock {ticker} ({company_name}) for Sharia compliance.

SCREENING RESULTS:
- Overall Decision: {decision}
- Summary: {summary}
- Business Activity Status: {business_status}
- Financial Ratios Status: {ratio_status}
"""
        
        if failed_ratios:
            prompt += f"- Failed Ratios: {', '.join(failed_ratios)}\n"
        
        if purification_pct and purification_pct > 0:
            prompt += f"- Income Purification Required: {purification_pct:.2f}%\n"
        
        if question:
            prompt += f"\nSpecific Question: {question}\n"
        else:
            prompt += "\nPlease explain this screening result in detail. Help me understand:\n"
            prompt += "1. Why the stock received this compliance decision\n"
            prompt += "2. What the key factors were in the evaluation\n"
            prompt += "3. What actions I should take as a Muslim investor\n"
            prompt += "4. Any important considerations or caveats\n"
        
        return prompt


# Singleton instance
_claude_agent = None


def get_agent() -> ClaudeAgent:
    """Get singleton Claude agent instance"""
    global _claude_agent
    if _claude_agent is None:
        _claude_agent = ClaudeAgent()
    return _claude_agent


def explain_result(screening_result: Dict, question: Optional[str] = None) -> Dict:
    """
    Get AI explanation for screening result
    
    Args:
        screening_result: Screening result to explain
        question: Optional specific question
        
    Returns:
        AI explanation
    """
    agent = get_agent()
    return agent.explain_screening_result(screening_result, question)


def ask_question(question: str, context: Optional[Dict] = None) -> Dict:
    """
    Ask AI a question about Sharia compliance
    
    Args:
        question: User's question
        context: Optional context
        
    Returns:
        AI answer
    """
    agent = get_agent()
    return agent.answer_question(question, context)
