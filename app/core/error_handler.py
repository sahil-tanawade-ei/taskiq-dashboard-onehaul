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
    APP_VALIDATION_ERROR = "app_validation_error"
    APP_DATABASE_ERROR = "app_database_error"
    APP_AUTHENTICATION_ERROR = "app_authentication_error"
    APP_AUTHORIZATION_ERROR = "app_authorization_error"
    APP_NOT_FOUND_ERROR = "app_not_found_error"
    APP_INTERNAL_ERROR = "app_internal_error"
    APP_EXTERNAL_SERVICE_ERROR = "app_external_service_error"
    APP_BUSINESS_LOGIC_ERROR = "app_business_logic_error"
    APP_SERIALIZATION_ERROR = "app_serialization_error"


# ====================== Base Error ======================
class AppError(Exception):
    def __init__(
            self,
            message: str,
            error_type: ErrorType = ErrorType.APP_INTERNAL_ERROR,
            status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
            details: dict[str, Any] | None = None
    ):
        self.message = message
        self.error_type = error_type
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


# ====================== Specific Error Classes ======================
class AppValidationError(AppError):
    def __init__(self, message: str = "Validation failed", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_VALIDATION_ERROR, status.HTTP_400_BAD_REQUEST, details)

class AppDatabaseError(AppError):
    def __init__(self, message: str = "Database error", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_DATABASE_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR, details)

class AppAuthenticationError(AppError):
    def __init__(self, message: str = "Authentication failed", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_AUTHENTICATION_ERROR, status.HTTP_401_UNAUTHORIZED, details)

class AppAuthorizationError(AppError):
    def __init__(self, message: str = "Access forbidden", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_AUTHORIZATION_ERROR, status.HTTP_403_FORBIDDEN, details)

class AppNotFoundError(AppError):
    def __init__(self, message: str = "Resource not found", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND, details)

class AppExternalServiceError(AppError):
    def __init__(self, message: str = "External service failure", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_EXTERNAL_SERVICE_ERROR, status.HTTP_502_BAD_GATEWAY, details)

class AppBusinessLogicError(AppError):
    def __init__(self, message: str = "Business rule violation", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_BUSINESS_LOGIC_ERROR, status.HTTP_422_UNPROCESSABLE_ENTITY, details)

class AppSerializationError(AppError):
    def __init__(self, message: str = "Serialization error", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_SERIALIZATION_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR, details)

class AppNotImplementedError(AppError):
    def __init__(self, message: str = "Not implemented", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_INTERNAL_ERROR, status.HTTP_501_NOT_IMPLEMENTED, details)


# ====================== Exception Handlers ======================
async def app_exception_handler(request: Request, exc: AppError) -> JSONResponse:
    traceback_str = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))

    logger.error(
        f"AppError occurred: {exc.error_type} - {exc.message} | Path: {request.url.path} | Method: {request.method} | Client: {getattr(request.client, 'host', None)} | Details: {exc.details}\nTraceback:\n{traceback_str}"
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
    logger.warning(f"Validation error at {request.url.path}: {exc.errors()}")

    # Build {field: message} format
    error_dict = {}
    for err in exc.errors():
        loc = err.get("loc")
        msg = err.get("msg")
        if loc:
            # Handle nested fields (e.g., body -> field1 -> subfield)
            field = ".".join(str(l) for l in loc if l != "body")
            error_dict[field] = msg
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "type": ErrorType.APP_VALIDATION_ERROR,
                "message": "Request validation failed",
                "details": error_dict
            }
        }
    )


async def http_exception_handler(request: Request, exc: FastAPIHTTPException) -> JSONResponse:
    logger.warning(f"HTTPException: {exc.status_code} - {exc.detail} | Path: {request.url.path} | Method: {request.method} | Client: {getattr(request.client, 'host', None)}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "type": ErrorType.APP_INTERNAL_ERROR,
                "message": exc.detail
            }
        }
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        f"Unhandled Exception: {exc} | Path: {request.url.path} | Method: {request.method} | Client: {getattr(request.client, 'host', None)}\nTraceback:\n{traceback.format_exc()}"
    )
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "type": ErrorType.APP_INTERNAL_ERROR,
                "message": "An unexpected error occurred.",
                "details": {}
            }
        }
    )

# ====================== Register Exception Handlers ======================
def register_exception_handlers(app):
    app.add_exception_handler(AppError, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(FastAPIHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
