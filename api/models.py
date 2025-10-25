from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class URLStatus(str, Enum):
    """URL status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"


class URLCreate(BaseModel):
    """Model for creating a new URL"""
    original_url: HttpUrl = Field(..., description="The original URL to be shortened")
    custom_code: Optional[str] = Field(None, description="Custom short code (optional)")
    expires_at: Optional[datetime] = Field(None, description="Expiration date (optional)")


class URLResponse(BaseModel):
    """Model for URL response"""
    short_code: str = Field(..., description="The generated short code")
    short_url: str = Field(..., description="The complete short URL")
    original_url: str = Field(..., description="The original URL")
    created_at: datetime = Field(..., description="Creation timestamp")
    click_count: int = Field(default=0, description="Number of clicks")
    is_active: bool = Field(default=True, description="Whether the URL is active")
    expires_at: Optional[datetime] = Field(None, description="Expiration date")


class URLUpdate(BaseModel):
    """Model for updating a URL"""
    is_active: Optional[bool] = Field(None, description="Activate/deactivate the URL")
    expires_at: Optional[datetime] = Field(None, description="Set expiration date")


class URLList(BaseModel):
    """Model for URL list response"""
    urls: list[URLResponse] = Field(..., description="List of URLs")
    total: int = Field(..., description="Total number of URLs")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Number of URLs per page")


class ErrorResponse(BaseModel):
    """Model for error responses"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
    status_code: int = Field(..., description="HTTP status code")


class HealthResponse(BaseModel):
    """Model for health check response"""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(..., description="Current timestamp")
    version: str = Field(..., description="API version")
    database: str = Field(..., description="Database connection status")
