import logging
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.core.config import get_settings
import os

settings = get_settings()

os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)

logger = logging.getLogger("urlshortener")
logger.setLevel(logging.INFO)
fh = logging.FileHandler(settings.LOG_FILE)
formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)

class RequestLoggerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = None
        try:
            response = await call_next(request)
            return response
        finally:
            duration = time.time() - start
            logger.info(
                'method=%s path=%s status=%s duration_ms=%.2f ip=%s ua="%s"',
                request.method,
                request.url.path,
                response.status_code if response else "NA",
                duration * 1000.0,
                request.client.host if request.client else "unknown",
                request.headers.get("user-agent", "-")[:200],
            )
