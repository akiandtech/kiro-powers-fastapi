import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("app")


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except Exception as exc:
            logger.exception("unhandled exception", exc_info=exc)
            return JSONResponse(
                status_code=500,
                content={"error": {"message": "Internal server error", "code": "INTERNAL_ERROR"}},
            )
