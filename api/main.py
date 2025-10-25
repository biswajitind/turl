import os
import logging
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .database import db
from .models import URLCreate, URLResponse, URLUpdate, URLList, ErrorResponse, HealthResponse
from .url_service import URLService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get configuration from environment
BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")
API_VERSION = "1.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting TURL API server...")
    await db.connect()
    logger.info("TURL API server started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down TURL API server...")
    await db.disconnect()
    logger.info("TURL API server shut down")


# Create FastAPI application
app = FastAPI(
    title="TURL - Tiny URL Service",
    description="A simple, scalable URL shortening service",
    version=API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    db_healthy = await db.health_check()
    
    return HealthResponse(
        status="healthy" if db_healthy else "unhealthy",
        timestamp=datetime.utcnow(),
        version=API_VERSION,
        database="connected" if db_healthy else "disconnected"
    )


@app.post("/urls", response_model=URLResponse, tags=["URLs"])
async def create_short_url(url_data: URLCreate):
    """Create a new short URL"""
    try:
        return await URLService.create_short_url(url_data, BASE_URL)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating URL: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/urls/{short_code}", response_model=URLResponse, tags=["URLs"])
async def get_url_info(short_code: str):
    """Get URL information by short code"""
    url_info = await URLService.get_url_by_code(short_code)
    
    if not url_info:
        raise HTTPException(status_code=404, detail="URL not found")
    
    # Update the short_url with current base URL
    url_info.short_url = f"{BASE_URL}/{short_code}"
    return url_info


@app.get("/urls", response_model=URLList, tags=["URLs"])
async def get_all_urls(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(100, ge=1, le=1000, description="Number of URLs per page")
):
    """Get all URLs with pagination"""
    skip = (page - 1) * per_page
    urls, total = await URLService.get_all_urls(skip, per_page, BASE_URL)
    
    return URLList(
        urls=urls,
        total=total,
        page=page,
        per_page=per_page
    )


@app.put("/urls/{short_code}", response_model=URLResponse, tags=["URLs"])
async def update_url(short_code: str, update_data: URLUpdate):
    """Update URL information"""
    url_info = await URLService.update_url(short_code, update_data)
    
    if not url_info:
        raise HTTPException(status_code=404, detail="URL not found")
    
    # Update the short_url with current base URL
    url_info.short_url = f"{BASE_URL}/{short_code}"
    return url_info


@app.delete("/urls/{short_code}", tags=["URLs"])
async def delete_url(short_code: str):
    """Delete a URL (soft delete)"""
    success = await URLService.delete_url(short_code)
    
    if not success:
        raise HTTPException(status_code=404, detail="URL not found")
    
    return {"message": "URL deleted successfully"}


@app.get("/{short_code}", tags=["Redirect"])
async def redirect_to_original(short_code: str):
    """Redirect to the original URL"""
    original_url = await URLService.get_original_url(short_code)
    
    if not original_url:
        raise HTTPException(status_code=404, detail="URL not found or expired")
    
    return RedirectResponse(url=original_url, status_code=302)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "TURL - Tiny URL Service",
        "version": API_VERSION,
        "docs": "/docs",
        "health": "/health",
        "api_base": "/urls"
    }


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return ErrorResponse(
        error=exc.detail,
        status_code=exc.status_code
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return ErrorResponse(
        error="Internal server error",
        detail=str(exc),
        status_code=500
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
