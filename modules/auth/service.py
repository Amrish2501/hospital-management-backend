from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Dict, Any, Optional, List
from datetime import datetime
from bson import ObjectId
import secrets

from core.security import (
    hash_password, 
    verify_password, 
    create_access_token, 
    create_refresh_token,
    verify_token
)
from core.permissions import Role, can_create_role
from core.email_service import email_service
from common.exceptions import (
    BadRequestException,
    UnauthorizedException,
    ConflictException,
    NotFoundException,
    ForbiddenException
)
from modules.auth.repository import AuthRepository
from modules.auth.schemas import (
    PatientRegisterRequest,
    LoginRequest,
    CreateUserRequest,
    ChangePasswordRequest
)


class AuthService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repository = AuthRepository(db)
        self.db = db
    
    async def register_patient(self, data: PatientRegisterRequest) -> Dict[str, Any]:
        """Register a new patient (public endpoint)"""
        # Check if email already exists
        existing_user = await self.repository.find_user_by_email(data.email)
        if existing_user:
            raise ConflictException("Email already registered")
        
        # Check if phone already exists
        if data.phone:
            existing_phone = await self.repository.find_user_by_phone(data.phone)
            if existing_phone:
                raise ConflictException("Phone number already registered")
        
        # Hash password
        hashed_password = hash_password(data.password)
        
        # Create user
        user_data = {
            "full_name": data.full_name,
            "email": data.email,
            "phone": data.phone,
            "password": hashed_password,
            "role": Role.PATIENT.value,
            "is_active": True
        }
        
        user = await self.repository.create_user(user_data)
        
        # Create patient profile
        patient_data = {
            "user_id": user["_id"],
            "date_of_birth": data.date_of_birth,
            "gender": data.gender,
            "address": data.address,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        await self.db.patients.insert_one(patient_data)
        
        # Send welcome email (async, don't wait for it)
        try:
            await email_service.send_registration_email(
                to_email=user["email"],
                full_name=user["full_name"],
                role=Role.PATIENT.value,
                password=None  # Patient registered themselves
            )
        except Exception as e:
            # Log error but don't fail registration
            pass
        
        return self._user_to_dict(user)
    
    async def login(self, data: LoginRequest) -> Dict[str, Any]:
        """Login user"""
        user = await self.repository.find_user_by_email(data.email)
        
        if not user:
            raise UnauthorizedException("Invalid credentials")
        
        if not verify_password(data.password, user["password"]):
            raise UnauthorizedException("Invalid credentials")
        
        if not user.get("is_active", True):
            raise ForbiddenException("Account is deactivated")
        
        # Create tokens
        token_data = {
            "sub": str(user["_id"]),
            "role": user["role"],
            "hospital_id": str(user.get("hospital_id")) if user.get("hospital_id") else None
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        # Save refresh token
        await self.repository.save_refresh_token(str(user["_id"]), refresh_token)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": self._user_to_dict(user)
        }
    
    async def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh access token"""
        # Verify refresh token
        payload = verify_token(refresh_token, "refresh")
        if not payload:
            raise UnauthorizedException("Invalid refresh token")
        
        # Check if token exists in database
        token_doc = await self.repository.find_refresh_token(refresh_token)
        if not token_doc:
            raise UnauthorizedException("Refresh token not found or revoked")
        
        # Get user
        user_id = payload.get("sub")
        user = await self.repository.find_user_by_id(user_id)
        
        if not user or not user.get("is_active", True):
            raise UnauthorizedException("User not found or inactive")
        
        # Create new access token
        token_data = {
            "sub": str(user["_id"]),
            "role": user["role"],
            "hospital_id": str(user.get("hospital_id")) if user.get("hospital_id") else None
        }
        
        access_token = create_access_token(token_data)
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
    
    async def logout(self, refresh_token: str) -> bool:
        """Logout user by revoking refresh token"""
        return await self.repository.revoke_refresh_token(refresh_token)
    
    async def create_user(self, data: CreateUserRequest, creator_user: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create user with role-based permissions
        DIRECTOR -> creates SUPER_ADMIN
        SUPER_ADMIN -> creates ADMIN, DOCTOR
        ADMIN -> creates DOCTOR
        """
        creator_role = Role(creator_user["role"])
        target_role = data.role
        
        # Check if creator can create this role
        if not can_create_role(creator_role, target_role):
            raise ForbiddenException(
                f"{creator_role.value} cannot create {target_role.value} accounts"
            )
        
        # Check if email already exists
        existing_user = await self.repository.find_user_by_email(data.email)
        if existing_user:
            raise ConflictException("Email already registered")
        
        # Check phone if provided
        if data.phone:
            existing_phone = await self.repository.find_user_by_phone(data.phone)
            if existing_phone:
                raise ConflictException("Phone number already registered")
        
        # Hash password
        hashed_password = hash_password(data.password)
        
        # Prepare user data
        user_data = {
            "full_name": data.full_name,
            "email": data.email,
            "phone": data.phone,
            "password": hashed_password,
            "role": target_role.value,
            "hospital_id": ObjectId(data.hospital_id) if data.hospital_id else creator_user.get("hospital_id"),
            "is_active": True
        }
        
        # Create user
        user = await self.repository.create_user(user_data)
        
        # If creating a doctor, create doctor profile
        if target_role == Role.DOCTOR:
            doctor_data = {
                "user_id": user["_id"],
                "hospital_id": user["hospital_id"],
                "qualification": data.qualification,
                "specialization": data.specialization,
                "registration_number": data.registration_number,
                "consultation_fee": data.consultation_fee,
                "department_id": ObjectId(data.department_id) if data.department_id else None,
                "experience_years": 0,
                "languages": [],
                "biography": "",
                "is_active": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            await self.db.doctors.insert_one(doctor_data)
        
        # Send welcome email with credentials (async, don't wait for it)
        try:
            await email_service.send_registration_email(
                to_email=user["email"],
                full_name=user["full_name"],
                role=target_role.value,
                password=data.password  # Send the password for admin-created accounts
            )
        except Exception as e:
            # Log error but don't fail user creation
            pass
        
        return self._user_to_dict(user)
    
    async def get_current_user(self, user_id: str) -> Dict[str, Any]:
        """Get current user details"""
        user = await self.repository.find_user_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return self._user_to_dict(user)
    
    async def list_users(
        self, 
        role: Optional[str], 
        hospital_id: Optional[str],
        current_user: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """List users filtered by role and hospital"""
        filters = {}
        
        # Parse role filter (can be comma-separated)
        if role:
            roles = [r.strip() for r in role.split(',')]
            if len(roles) == 1:
                filters["role"] = roles[0]
            else:
                filters["role"] = {"$in": roles}
        
        # Hospital filter
        if hospital_id:
            filters["hospital_id"] = ObjectId(hospital_id)
        elif current_user.get("hospital_id"):
            # Super Admin can only see users from their hospital
            filters["hospital_id"] = current_user["hospital_id"]
        
        users = await self.db.users.find(filters).to_list(length=1000)
        return [self._user_to_dict(user) for user in users]
    
    async def change_password(
        self, 
        user_id: str, 
        data: ChangePasswordRequest
    ) -> bool:
        """Change user password"""
        user = await self.repository.find_user_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        
        # Verify old password
        if not verify_password(data.old_password, user["password"]):
            raise BadRequestException("Current password is incorrect")
        
        # Hash new password
        new_password_hash = hash_password(data.new_password)
        
        # Update password
        success = await self.repository.change_password(user_id, new_password_hash)
        
        # Revoke all refresh tokens
        if success:
            await self.repository.revoke_all_user_tokens(user_id)
        
        return success
    
    async def forgot_password(self, email: str) -> str:
        """Generate password reset token"""
        user = await self.repository.find_user_by_email(email)
        if not user:
            # Don't reveal if email exists
            return "If email exists, password reset link has been sent"
        
        # Generate reset token
        reset_token = secrets.token_urlsafe(32)
        await self.repository.create_password_reset_token(str(user["_id"]), reset_token)
        
        # Send password reset email
        try:
            await email_service.send_password_reset_email(
                to_email=user["email"],
                full_name=user["full_name"],
                reset_token=reset_token
            )
        except Exception as e:
            # Log error but don't reveal to user
            pass
        
        return "If email exists, password reset link has been sent"
    
    async def reset_password(self, token: str, new_password: str) -> bool:
        """Reset password using token"""
        # Find valid token
        token_doc = await self.repository.find_password_reset_token(token)
        if not token_doc:
            raise BadRequestException("Invalid or expired reset token")
        
        # Hash new password
        new_password_hash = hash_password(new_password)
        
        # Update password
        user_id = str(token_doc["user_id"])
        success = await self.repository.change_password(user_id, new_password_hash)
        
        if success:
            # Delete used token
            await self.repository.delete_password_reset_token(token)
            # Revoke all refresh tokens
            await self.repository.revoke_all_user_tokens(user_id)
        
        return success
    
    def _user_to_dict(self, user: Dict[str, Any]) -> Dict[str, Any]:
        """Convert user document to dictionary"""
        return {
            "id": str(user["_id"]),
            "full_name": user["full_name"],
            "email": user["email"],
            "phone": user.get("phone"),
            "role": user["role"],
            "is_active": user.get("is_active", True),
            "hospital_id": str(user["hospital_id"]) if user.get("hospital_id") else None,
            "created_at": user["created_at"].isoformat() if user.get("created_at") else None
        }
