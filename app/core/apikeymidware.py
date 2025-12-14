from typing import Callable, Awaitable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import os

apiKey = os.getenv("API_KEY", "")
apiKeyHeader = "x-api-key"

excludedPaths = {"/docs", "/openapi.json", "/redoc", "/health"}

class ApiKeyMiddleware(BaseHTTPMiddleware):
    """
    Middleware to enforce API key authentication on incoming requests.

    ⚠️ WARNING:
    - This middleware checks for a specific API key in request headers.
    - Ensure the API key is kept secret and secure.
    - Avoid using in production without HTTPS to prevent interception.
    """
    async def dispatch(
        self, request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        
        if request.method == "OPTIONS":
            return await call_next(request)
        
        # Skip API key check for excluded paths
        if request.url.path in excludedPaths:
            return await call_next(request)

        # Extract API key from headers
        request_api_key = request.headers.get(apiKeyHeader)
        if request_api_key != apiKey:
            return Response(
                content="Unauthorized: Invalid or missing API key",
                status_code=401,
            )

        return await call_next(request)