import traceback
from enum import Enum
from typing import Any

from fastapi import Request, status
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger


# ====================== Error Types ======================
class ErrorType(str, Enum):
    VALIDATION_ERROR = "validation_error"
    DATABASE_ERROR = "database_error"
    AUTHENTICATION_ERROR = "authentication_error"
    AUTHORIZATION_ERROR = "authorization_error"
    NOT_FOUND_ERROR = "not_found_error"
    INTERNAL_ERROR = "internal_error"
    EXTERNAL_SERVICE_ERROR = "external_service_error"
    BUSINESS_LOGIC_ERROR = "business_logic_error"


# ====================== Base Error ======================
class AppError(Exception):
    def __init__(
            self,
            message: str,
            error_type: ErrorType = ErrorType.INTERNAL_ERROR,
            status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
            details: dict[str, Any] | None = None
    ):
        self.message = message
        self.error_type = error_type
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


# ====================== Specific Error Classes ======================
class ValidationError(AppError):
    def __init__(self, message: str = "Validation failed", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.VALIDATION_ERROR, status.HTTP_400_BAD_REQUEST, details)


class DatabaseError(AppError):
    def __init__(self, message: str = "Database error", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.DATABASE_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR, details)


class AuthenticationError(AppError):
    def __init__(self, message: str = "Authentication failed", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.AUTHENTICATION_ERROR, status.HTTP_401_UNAUTHORIZED, details)


class AuthorizationError(AppError):
    def __init__(self, message: str = "Access forbidden", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.AUTHORIZATION_ERROR, status.HTTP_403_FORBIDDEN, details)


class NotFoundError(AppError):
    def __init__(self, message: str = "Resource not found", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND, details)


class ExternalServiceError(AppError):
    def __init__(self, message: str = "External service failure", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.EXTERNAL_SERVICE_ERROR, status.HTTP_502_BAD_GATEWAY, details)


class BusinessLogicError(AppError):
    def __init__(self, message: str = "Business rule violation", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.BUSINESS_LOGIC_ERROR, status.HTTP_422_UNPROCESSABLE_ENTITY, details)


# ====================== Exception Handlers ======================
async def app_exception_handler(request: Request, exc: AppError) -> JSONResponse:
    traceback_str = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))

    logger.error(
        f"AppError occurred: {exc.error_type} - {exc.message} | Path: {request.url.path} | Details: {exc.details}\nTraceback:\n{traceback_str}"
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "type": exc.error_type,
                "message": exc.message,
                "details": exc.details
            }
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    logger.warning("Validation error at {path}: {errors}", path=request.url.path, errors=exc.errors())

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "type": ErrorType.VALIDATION_ERROR,
                "message": "Request validation failed",
                "details": exc.errors()
            }
        }
    )


async def http_exception_handler(request: Request, exc: FastAPIHTTPException) -> JSONResponse:
    logger.warning(f"HTTPException: {exc.status_code} - {exc.detail} | Path: {request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "type": ErrorType.INTERNAL_ERROR,
                "message": exc.detail
            }
        }
    )


# ====================== Register Exception Handlers ======================
def register_exception_handlers(app):
    app.add_exception_handler(AppError, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(FastAPIHTTPException, http_exception_handler)
