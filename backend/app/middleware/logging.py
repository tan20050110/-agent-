import time
import logging

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("agent-platform")


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.time()
        response = await call_next(request)
        elapsed = time.time() - start
        logger.info(f"{request.method} {request.url.path} → {response.status_code} ({elapsed:.3f}s)")
        return response
