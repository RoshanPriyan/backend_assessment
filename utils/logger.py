import structlog
from middleware.request_id import request_id_var

logger = structlog.get_logger()


def log_info(message, **kwargs):
    return logger.info(
        message,
        request_id=request_id_var.get(),
        **kwargs
    )