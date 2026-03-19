"""
AI Q&A Endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
import asyncio

from core.ai.claude_agent import explain_result, ask_question

logger = logging.getLogger(__name__)
router = APIRouter()


class QuestionRequest(BaseModel):
    """Request model for AI questions"""
    question: str
    ticker: Optional[str] = None
    context: Optional[dict] = None


class ExplainRequest(BaseModel):
    """Request model for explaining screening results"""
    screening_result: dict
    specific_question: Optional[str] = None


@router.post("/ask")
async def ask_ai(request: QuestionRequest):
    """
    Ask AI a question about Sharia compliance
    
    Args:
        request: Question request with optional context
        
    Returns:
        AI-generated answer
    """
    try:
        if not request.question or len(request.question.strip()) < 3:
            raise HTTPException(
                status_code=400,
                detail="Question must be at least 3 characters"
            )
        
        logger.info(f"AI question: {request.question[:50]}...")
        
        # If ticker provided, fetch screening result as context
        context = request.context
        if request.ticker and not context:
            try:
                from core.screener.orchestrator import screen_stock as orchestrator_screen
                result = await asyncio.to_thread(orchestrator_screen, request.ticker)
                if result.get("success"):
                    context = result["data"]
            except Exception as e:
                logger.warning(f"Could not fetch context for {request.ticker}: {str(e)}")
        
        # Ask AI
        result = await asyncio.to_thread(ask_question, request.question, context)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=503,
                detail=result.get("error", "AI service unavailable")
            )
        
        return {
            "success": True,
            "question": request.question,
            "answer": result.get("answer"),
            "model": result.get("model"),
            "has_context": context is not None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in AI Q&A: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


@router.post("/explain")
async def explain_screening(request: ExplainRequest):
    """
    Get AI explanation for a screening result
    
    Args:
        request: Screening result to explain
        
    Returns:
        AI-generated explanation
    """
    try:
        if not request.screening_result:
            raise HTTPException(
                status_code=400,
                detail="Screening result is required"
            )
        
        logger.info(f"Explaining screening for {request.screening_result.get('ticker')}")
        
        # Get explanation
        result = await asyncio.to_thread(
            explain_result,
            request.screening_result,
            request.specific_question
        )
        
        if not result.get("success"):
            raise HTTPException(
                status_code=503,
                detail=result.get("error", "AI service unavailable")
            )
        
        return {
            "success": True,
            "ticker": request.screening_result.get("ticker"),
            "explanation": result.get("explanation"),
            "model": result.get("model")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error explaining screening: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error generating explanation: {str(e)}"
        )


@router.get("/status")
async def ai_status():
    """
    Check if AI service is available
    
    Returns:
        AI service status
    """
    try:
        from core.ai.claude_agent import get_agent
        
        agent = get_agent()
        is_available = agent.is_available()
        
        return {
            "success": True,
            "ai_available": is_available,
            "message": "AI service is available" if is_available else "AI service not configured (ANTHROPIC_API_KEY missing)"
        }
        
    except Exception as e:
        logger.error(f"Error checking AI status: {str(e)}")
        return {
            "success": False,
            "ai_available": False,
            "message": f"Error: {str(e)}"
        }
