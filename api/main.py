"""
FastAPI Main Application
"""

from dotenv import load_dotenv
load_dotenv()  # Load .env before anything reads env vars

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import screening, portfolio, search, ai, stock
from api.middleware.supabase_auth import SupabaseJWTMiddleware
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create FastAPI app
app = FastAPI(
    title="Sharia Stock Screener API",
    description="AI-powered Sharia compliance screening for Indonesian stocks using AAOIFI standards",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS settings from env
frontend_origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
allowed_origins = [origin.strip() for origin in frontend_origins.split(",") if origin.strip()]

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    SupabaseJWTMiddleware,
    public_paths=("/", "/health", "/docs", "/redoc", "/openapi.json"),
)

# Include routers — all under /api/v1 prefix
app.include_router(screening.router, prefix="/api/v1/screen", tags=["Screening"])
app.include_router(portfolio.router, prefix="/api/v1/screen", tags=["Portfolio"])
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])
app.include_router(ai.router, prefix="/api/v1", tags=["AI Assistant"])
app.include_router(stock.router, prefix="/api/v1/stock", tags=["Stock Data"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Sharia Stock Screener API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "screen_stock": "GET /api/v1/screen/{ticker}",
            "screen_portfolio": "POST /api/v1/screen/portfolio",
            "search_stocks": "GET /api/v1/search",
            "ask_ai": "POST /api/v1/ask",
            "issi_list": "GET /api/v1/search/issi",
            "stock_history": "GET /api/v1/stock/{ticker}/history"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "sharia-stock-screener"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
