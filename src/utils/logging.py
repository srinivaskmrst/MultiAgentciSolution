"""Centralized JSON logging and HTTP request correlation."""
import json, logging
from contextvars import ContextVar
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from src.config.settings import Settings
from src.utils.execution import ExecutionTimer
request_id_context: ContextVar[str | None] = ContextVar("request_id", default=None)
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {"timestamp": datetime.now(UTC).isoformat(), "level": record.levelname, "logger": record.name, "message": record.getMessage(), "request_id": request_id_context.get()}
        if record.exc_info: payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)
def configure_logging(settings: Settings) -> None:
    root = logging.getLogger()
    if getattr(root, "_travel_planner_configured", False): return
    directory = Path(settings.log_dir); directory.mkdir(parents=True, exist_ok=True)
    formatter = JsonFormatter()
    for handler in (logging.StreamHandler(), logging.FileHandler(directory / "travel_planner.log", encoding="utf-8")):
        handler.setFormatter(formatter); root.addHandler(handler)
    root.setLevel(settings.log_level.upper()); root._travel_planner_configured = True
class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        token = request_id_context.set(request.headers.get("X-Request-ID", str(uuid4())))
        timer, logger = ExecutionTimer("http_request"), logging.getLogger("travel_planner.api")
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id_context.get() or ""
            logger.info("http_request_completed method=%s path=%s status=%s", request.method, request.url.path, response.status_code)
            return response
        except Exception:
            logger.exception("http_request_failed"); raise
        finally:
            logger.info("http_request_timing elapsed_ms=%s", timer.stop()); request_id_context.reset(token)
