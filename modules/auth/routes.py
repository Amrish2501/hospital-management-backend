from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from core.database import get_database
from core.dependencies import get_current_user, require_role
from core.permissions import Role
from common.response import success_response, error_response
from modules.auth.service import AuthService
from modules.auth.schemas import (
    PatientRegisterRequest,
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    ChangePasswordRequest,
    CreateUserRequest,
    UserResponse
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_patient(
    data: PatientRegisterRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Public endpoint for patient registration"""
    service = AuthService(db)
    user = await service.register_patient(data)
    return success_response(user, "Patient registered successfully")


@router.post("/login", response_model=LoginResponse)
async def login(
    data: LoginRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Login for all roles"""
    service = AuthService(db)
    result = await service.login(data)
    return result


@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Refresh access token"""
    service = AuthService(db)
    result = await service.refresh_access_token(data.refresh_token)
    return result


@router.post("/logout")
async def logout(
    data: RefreshTokenRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Logout user"""
    service = AuthService(db)
    await service.logout(data.refresh_token)
    return success_response(None, "Logged out successfully")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get current user information"""
    service = AuthService(db)
    user = await service.get_current_user(str(current_user["_id"]))
    return user


@router.get("/users")
async def list_users(
    role: str = None,
    hospital_id: str = None,
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """List users (filtered by role and hospital)"""
    service = AuthService(db)
    users = await service.list_users(role, hospital_id, current_user)
    return success_response(users, "Users retrieved successfully")


@router.post("/change-password")
async def change_password(
    data: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Change user password"""
    service = AuthService(db)
    await service.change_password(str(current_user["_id"]), data)
    return success_response(None, "Password changed successfully")


@router.post("/forgot-password")
async def forgot_password(
    data: ForgotPasswordRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Request password reset"""
    service = AuthService(db)
    message = await service.forgot_password(data.email)
    return success_response(None, message)


@router.post("/reset-password")
async def reset_password(
    data: ResetPasswordRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Reset password using token"""
    service = AuthService(db)
    await service.reset_password(data.token, data.new_password)
    return success_response(None, "Password reset successfully")


# Role-based user creation endpoints

@router.post("/create-super-admin", status_code=status.HTTP_201_CREATED)
async def create_super_admin(
    data: CreateUserRequest,
    current_user: dict = Depends(require_role(Role.DIRECTOR)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """DIRECTOR creates SUPER_ADMIN"""
    data.role = Role.SUPER_ADMIN
    service = AuthService(db)
    user = await service.create_user(data, current_user)
    return success_response(user, "Super Admin created successfully")


@router.post("/create-admin", status_code=status.HTTP_201_CREATED)
async def create_admin(
    data: CreateUserRequest,
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """SUPER_ADMIN creates ADMIN"""
    data.role = Role.ADMIN
    service = AuthService(db)
    user = await service.create_user(data, current_user)
    return success_response(user, "Admin created successfully")


@router.post("/create-doctor", status_code=status.HTTP_201_CREATED)
async def create_doctor(
    data: CreateUserRequest,
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN, Role.ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """SUPER_ADMIN or ADMIN creates DOCTOR"""
    data.role = Role.DOCTOR
    service = AuthService(db)
    user = await service.create_user(data, current_user)
    return success_response(user, "Doctor created successfully")
