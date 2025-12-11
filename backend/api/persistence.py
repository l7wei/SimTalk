"""
Integration module for MongoDB persistence
Connects the Multi-Agent Chat API with MongoDB storage
"""

from typing import Optional, Dict, Any
from datetime import datetime
import os
import sys

# Add parent directory to path only if needed
if __name__ == "__main__":
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)

try:
    from mongo_api.database import get_database
    from mongo_api.models import Agent as MongoAgent, Chat as MongoChat
    MONGO_AVAILABLE = True
except ImportError:
    MONGO_AVAILABLE = False
    print("Warning: MongoDB integration not available. Install pymongo to enable persistence.")


class PersistenceService:
    """Service for persisting chat data to MongoDB."""
    
    def __init__(self):
        self.db = None
        if MONGO_AVAILABLE:
            try:
                self.db = get_database()
            except Exception as e:
                print(f"Warning: Could not connect to MongoDB: {e}")
    
    def save_agent(self, agent_data: Dict[str, Any]) -> bool:
        """Save agent to MongoDB."""
        if not self.db:
            return False
        
        try:
            collection = self.db["agent"]
            
            # Check if agent already exists
            existing = collection.find_one({"uid": agent_data["uid"]})
            if existing:
                # Update
                collection.update_one(
                    {"uid": agent_data["uid"]},
                    {"$set": agent_data}
                )
            else:
                # Insert
                collection.insert_one(agent_data)
            return True
        except Exception as e:
            print(f"Error saving agent: {e}")
            return False
    
    def load_agent(self, agent_uid: str) -> Optional[Dict[str, Any]]:
        """Load agent from MongoDB."""
        if not self.db:
            return None
        
        try:
            collection = self.db["agent"]
            agent = collection.find_one({"uid": agent_uid})
            if agent:
                agent.pop("_id", None)
            return agent
        except Exception as e:
            print(f"Error loading agent: {e}")
            return None
    
    def save_message(self, message_data: Dict[str, Any]) -> bool:
        """Save chat message to MongoDB."""
        if not self.db:
            return False
        
        try:
            collection = self.db["chat"]
            collection.insert_one(message_data)
            return True
        except Exception as e:
            print(f"Error saving message: {e}")
            return False
    
    def load_messages(self, session_id: str, limit: int = 100) -> list:
        """Load chat messages from MongoDB."""
        if not self.db:
            return []
        
        try:
            collection = self.db["chat"]
            messages = list(
                collection.find({"session_id": session_id})
                .sort("created_at", -1)
                .limit(limit)
            )
            # Remove MongoDB _id field
            for msg in messages:
                msg.pop("_id", None)
            return messages
        except Exception as e:
            print(f"Error loading messages: {e}")
            return []
    
    def save_session(self, session_data: Dict[str, Any]) -> bool:
        """Save session metadata to MongoDB."""
        if not self.db:
            return False
        
        try:
            collection = self.db["sessions"]
            
            # Check if session exists
            existing = collection.find_one({"session_id": session_data["session_id"]})
            if existing:
                # Update
                collection.update_one(
                    {"session_id": session_data["session_id"]},
                    {"$set": session_data}
                )
            else:
                # Insert
                collection.insert_one(session_data)
            return True
        except Exception as e:
            print(f"Error saving session: {e}")
            return False
    
    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load session metadata from MongoDB."""
        if not self.db:
            return None
        
        try:
            collection = self.db["sessions"]
            session = collection.find_one({"session_id": session_id})
            if session:
                session.pop("_id", None)
            return session
        except Exception as e:
            print(f"Error loading session: {e}")
            return None
    
    def is_available(self) -> bool:
        """Check if MongoDB persistence is available."""
        return self.db is not None


# Singleton instance
_persistence_service = None

def get_persistence_service() -> PersistenceService:
    """Get or create persistence service instance."""
    global _persistence_service
    if _persistence_service is None:
        _persistence_service = PersistenceService()
    return _persistence_service
