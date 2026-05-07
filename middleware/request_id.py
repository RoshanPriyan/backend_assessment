import uuid
from contextvars import ContextVar

request_id_var = ContextVar("request_id", default=None)


class RequestIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = f"req_{uuid.uuid4().hex[:8]}"
        request_id_var.set(request_id)

        response = self.get_response(request)
        response["X-Request-ID"] = request_id
        return response