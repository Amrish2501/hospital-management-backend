from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from core.security import hash_password
from core.permissions import Role


class AuthRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user"""
        user_data["created_at"] = datetime.utcnow()
        user_data["updated_at"] = datetime.utcnow()
        user_data["is_active"] = True
        
        result = await self.db.users.insert_one(user_data)
        user_data["_id"] = result.inserted_id
        return user_data
    
    async def find_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Find user by email"""
        return await self.db.users.find_one({"email": email})
    
    async def find_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Find user by ID"""
        return await self.db.users.find_one({"_id": ObjectId(user_id)})
    
    async def find_user_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        """Find user by phone"""
        return await self.db.users.find_one({"phone": phone})
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> bool:
        """Update user"""
        update_data["updated_at"] = datetime.utcnow()
        result = await self.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def save_refresh_token(self, user_id: str, token: str, expires_days: int = 7):
        """Save refresh token"""
        await self.db.refresh_tokens.insert_one({
            "user_id": ObjectId(user_id),
            "token": token,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(days=expires_days)
        })
    
    async def find_refresh_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Find refresh token"""
        return await self.db.refresh_tokens.find_one({"token": token})
    
    async def revoke_refresh_token(self, token: str) -> bool:
        """Revoke refresh token"""
        result = await self.db.refresh_tokens.delete_one({"token": token})
        return result.deleted_count > 0
    
    async def revoke_all_user_tokens(self, user_id: str) -> int:
        """Revoke all refresh tokens for a user"""
        result = await self.db.refresh_tokens.delete_many({"user_id": ObjectId(user_id)})
        return result.deleted_count
    
    async def create_password_reset_token(self, user_id: str, token: str):
        """Create password reset token"""
        await self.db.password_reset_tokens.insert_one({
            "user_id": ObjectId(user_id),
            "token": token,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=1)
        })
    
    async def find_password_reset_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Find password reset token"""
        return await self.db.password_reset_tokens.find_one({
            "token": token,
            "expires_at": {"$gt": datetime.utcnow()}
        })
    
    async def delete_password_reset_token(self, token: str):
        """Delete password reset token"""
        await self.db.password_reset_tokens.delete_one({"token": token})
    
    async def change_password(self, user_id: str, new_password_hash: str) -> bool:
        """Change user password"""
        result = await self.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "password": new_password_hash,
                "updated_at": datetime.utcnow()
            }}
        )
        return result.modified_count > 0
