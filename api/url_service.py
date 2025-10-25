import string
import math
from datetime import datetime
from typing import Optional
from fastapi import HTTPException
from .database import db
from .models import URLCreate, URLResponse, URLUpdate
import logging

logger = logging.getLogger(__name__)


class URLService:
    """Service class for URL operations"""
    
    # Base62 character set for URL encoding
    BASE62_CHARS = string.ascii_letters + string.digits  # A-Z, a-z, 0-9
    BASE62_LENGTH = 6
    
    @classmethod
    def encode_sequence(cls, sequence: int) -> str:
        """Convert sequence number to base62 encoded string"""
        if sequence <= 0:
            raise ValueError("Sequence must be positive")
        
        result = ""
        while sequence > 0:
            result = cls.BASE62_CHARS[sequence % 62] + result
            sequence //= 62
        
        # Pad with leading zeros to ensure consistent length
        return result.zfill(cls.BASE62_LENGTH)
    
    @classmethod
    def decode_sequence(cls, encoded: str) -> int:
        """Convert base62 encoded string back to sequence number"""
        result = 0
        for char in encoded:
            if char not in cls.BASE62_CHARS:
                raise ValueError(f"Invalid character in encoded string: {char}")
            result = result * 62 + cls.BASE62_CHARS.index(char)
        return result
    
    @classmethod
    def is_valid_short_code(cls, short_code: str) -> bool:
        """Validate short code format"""
        if not short_code or len(short_code) != cls.BASE62_LENGTH:
            return False
        
        return all(char in cls.BASE62_CHARS for char in short_code)
    
    @classmethod
    async def create_short_url(cls, url_data: URLCreate, base_url: str) -> URLResponse:
        """Create a new short URL"""
        try:
            # Check if custom code is provided
            if url_data.custom_code:
                if not cls.is_valid_short_code(url_data.custom_code):
                    raise HTTPException(
                        status_code=400,
                        detail="Custom code must be 6 characters long and contain only letters and numbers"
                    )
                
                # Check if custom code is available
                if not await db.is_short_code_available(url_data.custom_code):
                    raise HTTPException(
                        status_code=409,
                        detail="Custom code already exists"
                    )
                
                short_code = url_data.custom_code
            else:
                # Generate sequential short code
                sequence = await db.get_next_sequence()
                short_code = cls.encode_sequence(sequence)
            
            # Prepare URL document
            url_doc = {
                "short_code": short_code,
                "original_url": str(url_data.original_url),
                "created_at": datetime.utcnow(),
                "click_count": 0,
                "is_active": True,
                "expires_at": url_data.expires_at
            }
            
            # Insert into database
            result = await db.collection.insert_one(url_doc)
            
            if not result.inserted_id:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to create URL"
                )
            
            # Return URL response
            return URLResponse(
                short_code=short_code,
                short_url=f"{base_url}/{short_code}",
                original_url=str(url_data.original_url),
                created_at=url_doc["created_at"],
                click_count=0,
                is_active=True,
                expires_at=url_data.expires_at
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creating short URL: {e}")
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )
    
    @classmethod
    async def get_url_by_code(cls, short_code: str) -> Optional[URLResponse]:
        """Get URL information by short code"""
        try:
            if not cls.is_valid_short_code(short_code):
                return None
            
            url_doc = await db.collection.find_one({"short_code": short_code})
            
            if not url_doc:
                return None
            
            # Check if URL is expired
            if url_doc.get("expires_at") and url_doc["expires_at"] < datetime.utcnow():
                return None
            
            return URLResponse(
                short_code=url_doc["short_code"],
                short_url=f"http://localhost:8080/{url_doc['short_code']}",  # Will be set by caller
                original_url=url_doc["original_url"],
                created_at=url_doc["created_at"],
                click_count=url_doc.get("click_count", 0),
                is_active=url_doc.get("is_active", True),
                expires_at=url_doc.get("expires_at")
            )
            
        except Exception as e:
            logger.error(f"Error getting URL by code: {e}")
            return None
    
    @classmethod
    async def get_original_url(cls, short_code: str) -> Optional[str]:
        """Get original URL for redirection (increments click count)"""
        try:
            if not cls.is_valid_short_code(short_code):
                return None
            
            # Find and update click count atomically
            result = await db.collection.find_one_and_update(
                {"short_code": short_code, "is_active": True},
                {"$inc": {"click_count": 1}},
                return_document=True
            )
            
            if not result:
                return None
            
            # Check if URL is expired
            if result.get("expires_at") and result["expires_at"] < datetime.utcnow():
                return None
            
            return result["original_url"]
            
        except Exception as e:
            logger.error(f"Error getting original URL: {e}")
            return None
    
    @classmethod
    async def get_all_urls(cls, skip: int = 0, limit: int = 100, base_url: str = "") -> tuple[list[URLResponse], int]:
        """Get all URLs with pagination"""
        try:
            # Get total count
            total = await db.collection.count_documents({})
            
            # Get URLs with pagination
            cursor = db.collection.find({}).sort("created_at", -1).skip(skip).limit(limit)
            urls = []
            
            async for url_doc in cursor:
                urls.append(URLResponse(
                    short_code=url_doc["short_code"],
                    short_url=f"{base_url}/{url_doc['short_code']}",
                    original_url=url_doc["original_url"],
                    created_at=url_doc["created_at"],
                    click_count=url_doc.get("click_count", 0),
                    is_active=url_doc.get("is_active", True),
                    expires_at=url_doc.get("expires_at")
                ))
            
            return urls, total
            
        except Exception as e:
            logger.error(f"Error getting all URLs: {e}")
            return [], 0
    
    @classmethod
    async def update_url(cls, short_code: str, update_data: URLUpdate) -> Optional[URLResponse]:
        """Update URL information"""
        try:
            if not cls.is_valid_short_code(short_code):
                return None
            
            # Prepare update document
            update_doc = {}
            if update_data.is_active is not None:
                update_doc["is_active"] = update_data.is_active
            if update_data.expires_at is not None:
                update_doc["expires_at"] = update_data.expires_at
            
            if not update_doc:
                return None
            
            # Update the document
            result = await db.collection.find_one_and_update(
                {"short_code": short_code},
                {"$set": update_doc},
                return_document=True
            )
            
            if not result:
                return None
            
            return URLResponse(
                short_code=result["short_code"],
                short_url=f"http://localhost:8080/{result['short_code']}",  # Will be set by caller
                original_url=result["original_url"],
                created_at=result["created_at"],
                click_count=result.get("click_count", 0),
                is_active=result.get("is_active", True),
                expires_at=result.get("expires_at")
            )
            
        except Exception as e:
            logger.error(f"Error updating URL: {e}")
            return None
    
    @classmethod
    async def delete_url(cls, short_code: str) -> bool:
        """Delete a URL (soft delete by setting is_active to False)"""
        try:
            if not cls.is_valid_short_code(short_code):
                return False
            
            result = await db.collection.update_one(
                {"short_code": short_code},
                {"$set": {"is_active": False}}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error deleting URL: {e}")
            return False
