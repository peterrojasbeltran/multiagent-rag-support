from __future__ import annotations

from contextlib import contextmanager

from src.config import settings

try:
    from langfuse.otel import Langfuse
except Exception:  # pragma: no cover - fallback for environments without langfuse
    Langfuse = None


class LangfuseManager:
    def __init__(self) -> None:
        self._client = None
        if settings.langfuse_enabled and Langfuse is not None:
            self._client = Langfuse(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host,
            )

    @property
    def enabled(self) -> bool:
        return self._client is not None

    @property
    def client(self):
        return self._client

    @contextmanager
    def span(self, name: str, *, input_data=None, metadata=None):
        if not self._client:
            yield None
            return

        with self._client.start_as_current_span(name=name, input=input_data, metadata=metadata) as span:
            yield span

    def score_current_trace(self, *, name: str, value: float, comment: str, metadata=None) -> None:
        if not self._client:
            return
        self._client.score_current_trace(
            name=name,
            value=value,
            data_type="NUMERIC",
            comment=comment,
            metadata=metadata or {},
        )

    def flush(self) -> None:
        if self._client:
            self._client.flush()


langfuse_manager = LangfuseManager()
