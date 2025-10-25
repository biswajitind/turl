import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database connection and operations manager"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database = None
        self.collection = None
    
    async def connect(self):
        """Connect to MongoDB"""
        try:
            # Get MongoDB connection details from environment
            mongo_host = os.getenv("MONGO_HOST", "localhost")
            mongo_port = int(os.getenv("MONGO_PORT", "27017"))
            mongo_db = os.getenv("MONGO_DB_NAME", "turl")
            
            # Create MongoDB connection string
            mongo_url = f"mongodb://{mongo_host}:{mongo_port}"
            
            # Initialize MongoDB client
            self.client = AsyncIOMotorClient(mongo_url)
            self.database = self.client[mongo_db]
            self.collection = self.database.urls
            
            # Test the connection
            await self.client.admin.command('ping')
            logger.info(f"Connected to MongoDB at {mongo_url}")
            
            # Create indexes for better performance
            await self._create_indexes()
            
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            logger.info("Disconnected from MongoDB")
    
    async def _create_indexes(self):
        """Create database indexes for better performance"""
        try:
            # Create index on short_code for fast lookups
            await self.collection.create_index("short_code", unique=True)
            
            # Create index on created_at for sorting
            await self.collection.create_index("created_at")
            
            # Create index on is_active for filtering
            await self.collection.create_index("is_active")
            
            # Create compound index for efficient queries
            await self.collection.create_index([("is_active", 1), ("created_at", -1)])
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
    
    async def get_next_sequence(self) -> int:
        """Get the next sequence number for URL generation"""
        try:
            # Use MongoDB's findAndModify for atomic counter increment
            result = await self.database.counters.find_one_and_update(
                {"_id": "url_counter"},
                {"$inc": {"sequence": 1}},
                upsert=True,
                return_document=True
            )
            return result.get("sequence", 1)
        except Exception as e:
            logger.error(f"Error getting next sequence: {e}")
            # Fallback: count existing documents + 1
            count = await self.collection.count_documents({})
            return count + 1
    
    async def is_short_code_available(self, short_code: str) -> bool:
        """Check if a short code is available"""
        try:
            existing = await self.collection.find_one({"short_code": short_code})
            return existing is None
        except Exception as e:
            logger.error(f"Error checking short code availability: {e}")
            return False
    
    async def health_check(self) -> bool:
        """Check database health"""
        try:
            await self.client.admin.command('ping')
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False


# Global database instance
db = Database()
