import asyncio
from enum import Enum
from typing import Any

from fastapi import Request, status
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from app.core.config import settings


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
    APP_TIMEOUT_ERROR = "app_timeout_error"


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
        self.details = details
        super().__init__(message)


# ====================== Specific Errors ======================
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


class AppTimeoutError(AppError):
    def __init__(self, message: str = "Request timed out", details: dict[str, Any] | None = None):
        super().__init__(message, ErrorType.APP_TIMEOUT_ERROR, status.HTTP_504_GATEWAY_TIMEOUT, details)


# ====================== Common Response Builder ======================
def build_error_response(
        status_code: int, error_type: ErrorType, message: str, details: dict[str, Any]
) -> JSONResponse:
    try:
        content = {
            "success": False,
            "error": {
                "type": error_type,
                "message": message,
                "details": details
            }
        }
        if settings.DEBUG:
            import traceback
            # content["error"]["debug"] = traceback.format_stack()
        return JSONResponse(status_code=status_code, content=content)
    except Exception as e:
        logger.error(f"Critical failure while building error response: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": {"type": "critical", "message": "Internal Server Error"}}
        )


# ====================== Exception Handlers ======================
async def app_exception_handler(request: Request, exc: AppError):
    logger.exception(f"[{exc.error_type}] {exc.message} | Path: {request.url.path}")
    return build_error_response(exc.status_code, exc.error_type, exc.message, exc.details)


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error at {request.url.path}: {exc.errors()}")
    error_dict = {err.get("loc")[-1]: err.get("msg") for err in exc.errors() if err.get("loc")}
    return build_error_response(status.HTTP_422_UNPROCESSABLE_ENTITY, ErrorType.APP_VALIDATION_ERROR,
                                "Request validation failed", error_dict)


async def pydantic_validation_handler(request: Request, exc: ValidationError):
    logger.warning(f"Pydantic validation error at {request.url.path}: {exc.errors()}")
    return build_error_response(status.HTTP_422_UNPROCESSABLE_ENTITY, ErrorType.APP_VALIDATION_ERROR,
                                "Data validation failed", {"errors": exc.errors()})


async def http_exception_handler(request: Request, exc: FastAPIHTTPException):
    logger.warning(f"HTTPException {exc.status_code} - {exc.detail} at {request.url.path}")
    return build_error_response(exc.status_code, ErrorType.APP_INTERNAL_ERROR, str(exc.detail), {})


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.exception(f"Database error at {request.url.path}")
    if isinstance(exc, IntegrityError):
        return build_error_response(status.HTTP_409_CONFLICT, ErrorType.APP_DATABASE_ERROR,
                                    "Database integrity violation", {})
    elif isinstance(exc, OperationalError):
        return build_error_response(status.HTTP_503_SERVICE_UNAVAILABLE, ErrorType.APP_DATABASE_ERROR,
                                    "Database connection failed", {})
    return build_error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, ErrorType.APP_DATABASE_ERROR, "Database error",
                                {})


async def timeout_exception_handler(request: Request, exc: asyncio.TimeoutError):
    logger.error(f"Request timeout at {request.url.path}")
    return build_error_response(status.HTTP_504_GATEWAY_TIMEOUT, ErrorType.APP_TIMEOUT_ERROR, "The request timed out",
                                {})


async def unhandled_exception_handler(request: Request, exc: Exception):
    try:
        logger.exception(f"Unhandled Exception at {request.url.path}")
        return build_error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            ErrorType.APP_INTERNAL_ERROR,
            "An unexpected error occurred",
            {}
        )
    except Exception as handler_exc:
        logger.error(f"Critical failure in unhandled_exception_handler: {handler_exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": {"type": "critical", "message": "Internal Server Error"}}
        )


# ====================== Registration ======================
def register_exception_handlers(app):
    app.add_exception_handler(AppError, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ValidationError, pydantic_validation_handler)
    app.add_exception_handler(FastAPIHTTPException, http_exception_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
    app.add_exception_handler(asyncio.TimeoutError, timeout_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
