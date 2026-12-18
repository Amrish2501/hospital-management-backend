from typing import Any, Optional, Dict
from pydantic import BaseModel


class ApiResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Optional[Any] = None
    errors: Optional[Dict[str, Any]] = None


def success_response(data: Any = None, message: str = "Success") -> Dict[str, Any]:
    """Create a success response"""
    return {
        "success": True,
        "message": message,
        "data": data
    }


def error_response(message: str = "Error", errors: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create an error response"""
    return {
        "success": False,
        "message": message,
        "errors": errors
    }
