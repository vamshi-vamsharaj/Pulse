"""Request ID propagation middleware.

Assigns a unique ID to every incoming request (or reuses one supplied by an
upstream caller via the ``X-Request-ID`` header), exposes it on
``request.state.request_id``, echoes it back on the response, and binds it
into the logging context so every log line emitted while handling the
request can be correlated back to it.
"""

from __future__ import annotations

import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.constants import REQUEST_ID_HEADER
from app.core.logger import request_id_ctx_var


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Generates/propagates a request ID and binds it to the logging context."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        incoming_id = request.headers.get(REQUEST_ID_HEADER)
        request_id = incoming_id if incoming_id else uuid.uuid4().hex

        request.state.request_id = request_id
        ctx_token = request_id_ctx_var.set(request_id)

        try:
            response = await call_next(request)
        finally:
            request_id_ctx_var.reset(ctx_token)

        response.headers[REQUEST_ID_HEADER] = request_id
        return response