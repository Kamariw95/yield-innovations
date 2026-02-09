"""Exception handling middleware for consistent error responses.

This module provides centralized exception handling for the FastAPI
application, ensuring all errors return consistent JSON responses
with appropriate status codes and logging.
"""

import traceback
from typing import Callable

import structlog
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError

logger = structlog.get_logger()


class APIError(Exception):
    """Base exception for API errors with status code."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: dict | None = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class NotFoundError(APIError):
    """Resource not found."""

    def __init__(self, resource: str, identifier: str):
        super().__init__(
            message=f"{resource} not found: {identifier}",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"resource": resource, "identifier": identifier},
        )


class ValidationFailedError(APIError):
    """Request validation failed."""

    def __init__(self, message: str, errors: list[dict] | None = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details={"validation_errors": errors or []},
        )


class ServiceUnavailableError(APIError):
    """External service unavailable."""

    def __init__(self, service: str, reason: str | None = None):
        super().__init__(
            message=f"Service unavailable: {service}",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details={"service": service, "reason": reason},
        )


def create_error_response(
    status_code: int,
    message: str,
    error_type: str,
    details: dict | None = None,
    request_id: str | None = None,
) -> JSONResponse:
    """Create a standardized error response."""
    content = {
        "error": {
            "type": error_type,
            "message": message,
            "status_code": status_code,
        }
    }
    if details:
        content["error"]["details"] = details
    if request_id:
        content["error"]["request_id"] = request_id

    return JSONResponse(status_code=status_code, content=content)


def setup_exception_handlers(app: FastAPI) -> None:
    """Register exception handlers on the FastAPI app."""

    @app.exception_handler(APIError)
    async def api_error_handler(request: Request, exc: APIError) -> JSONResponse:
        """Handle custom API errors."""
        logger.warning(
            "API error",
            error_type=exc.__class__.__name__,
            message=exc.message,
            status_code=exc.status_code,
            path=request.url.path,
            method=request.method,
        )
        return create_error_response(
            status_code=exc.status_code,
            message=exc.message,
            error_type=exc.__class__.__name__,
            details=exc.details,
        )

    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError) -> JSONResponse:
        """Handle Pydantic validation errors."""
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            })

        logger.warning(
            "Validation error",
            path=request.url.path,
            method=request.method,
            error_count=len(errors),
        )
        return create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Request validation failed",
            error_type="ValidationError",
            details={"errors": errors},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Handle unhandled exceptions - last resort handler."""
        # Log full traceback for debugging
        logger.error(
            "Unhandled exception",
            path=request.url.path,
            method=request.method,
            exception_type=exc.__class__.__name__,
            exception_message=str(exc),
            traceback=traceback.format_exc(),
        )

        # Don't expose internal error details in production
        return create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="An internal error occurred. Please try again later.",
            error_type="InternalServerError",
        )


def create_exception_logging_middleware(app: FastAPI) -> Callable:
    """Create middleware that logs all request/response cycles."""

    @app.middleware("http")
    async def log_requests(request: Request, call_next: Callable) -> JSONResponse:
        """Log all incoming requests and their responses."""
        # Generate request ID for tracing
        import uuid

        request_id = str(uuid.uuid4())[:8]

        logger.info(
            "Request started",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            query=str(request.query_params) if request.query_params else None,
        )

        try:
            response = await call_next(request)

            logger.info(
                "Request completed",
                request_id=request_id,
                status_code=response.status_code,
            )

            # Add request ID to response headers for client-side debugging
            response.headers["X-Request-ID"] = request_id
            return response

        except Exception as exc:
            logger.error(
                "Request failed",
                request_id=request_id,
                exception_type=exc.__class__.__name__,
            )
            raise

    return log_requests
