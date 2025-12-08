# app/core/logging_middleware.py
import logging
from typing import Callable, Awaitable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

# Basic logging setup (you can configure handlers/formatters elsewhere)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("salesorganizer.api")


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Logs incoming requests and outgoing responses to the console.

    ⚠️ WARNING:
    - This middleware reads full request and response bodies into memory.
    - Avoid using in production with very large payloads or file uploads,
      or add size limits/truncation.
    """

    def __init__(self, app: ASGIApp, max_body_length: int = 1000) -> None:
        super().__init__(app)
        self.max_body_length = max_body_length

    async def dispatch(
        self, request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        # ---- Read and log request body ----
        try:
            raw_body = await request.body()
            body_to_log = raw_body.decode("utf-8", errors="replace")
        except Exception as exc:
            body_to_log = f"<failed to read body: {exc}>"

        if len(body_to_log) > self.max_body_length:
            body_to_log = body_to_log[: self.max_body_length] + "... [truncated]"

        logger.info(
            "📥 Incoming request: %s %s\nHeaders: %s\nBody: %s",
            request.method,
            request.url.path,
            dict(request.headers),
            body_to_log,
        )

        # Rebuild the request stream so downstream handlers can read body again
        async def receive():
            return {"type": "http.request", "body": raw_body, "more_body": False}

        request = Request(request.scope, receive=receive)

        # ---- Call the next middleware / endpoint ----
        response = await call_next(request)

        # ---- Read and log the response body ----
        # Response body is a stream; we need to consume and re-create it.
        resp_body = b""
        async for chunk in response.body_iterator:
            resp_body += chunk

        try:
            resp_text = resp_body.decode("utf-8", errors="replace")
        except Exception as exc:
            resp_text = f"<failed to decode response body: {exc}>"

        if len(resp_text) > self.max_body_length:
            resp_text = resp_text[: self.max_body_length] + "... [truncated]"

        logger.info(
            "📤 Outgoing response: %s %s\nStatus: %s\nBody: %s",
            request.method,
            request.url.path,
            response.status_code,
            resp_text,
        )

        # Return a new Response object with same metadata and full body
        new_response = Response(
            content=resp_body,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.media_type,
        )
        return new_response
