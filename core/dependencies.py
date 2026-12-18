from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from bson import ObjectId
from core.security import verify_token
from core.database import get_database
from core.permissions import Role, Permission, has_permission
from motor.motor_asyncio import AsyncIOMotorDatabase

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get current authenticated user"""
    token = credentials.credentials
    payload = verify_token(token, "access")
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated"
        )
    
    return user


async def get_current_active_user(
    current_user: dict = Depends(get_current_user)
):
    """Get current active user"""
    if not current_user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


def require_role(*allowed_roles: Role):
    """Dependency to check if user has required role"""
    async def role_checker(current_user: dict = Depends(get_current_active_user)):
        user_role = current_user.get("role")
        if user_role not in [role.value for role in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {', '.join([r.value for r in allowed_roles])}"
            )
        return current_user
    return role_checker


def require_permission(permission: Permission):
    """Dependency to check if user has required permission"""
    async def permission_checker(current_user: dict = Depends(get_current_active_user)):
        user_role = Role(current_user.get("role"))
        if not has_permission(user_role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required permission: {permission.value}"
            )
        return current_user
    return permission_checker


async def get_current_director(
    current_user: dict = Depends(require_role(Role.DIRECTOR))
):
    """Get current director user"""
    return current_user


async def get_current_super_admin(
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN))
):
    """Get current super admin or director user"""
    return current_user


async def get_current_admin(
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN, Role.ADMIN))
):
    """Get current admin, super admin, or director user"""
    return current_user


async def get_current_doctor(
    current_user: dict = Depends(require_role(Role.DOCTOR))
):
    """Get current doctor user"""
    return current_user


async def get_current_patient(
    current_user: dict = Depends(require_role(Role.PATIENT))
):
    """Get current patient user"""
    return current_user
