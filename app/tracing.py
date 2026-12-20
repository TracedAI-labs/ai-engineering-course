"""Tracing with the OpenTelemetry SDK: finished spans go to a file, one JSON object per line.

Spans carry names, timings, model ids and token counts. They never carry message text.
"""
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

from app.settings import TRACE_FILE

TRACER_NAME = "paperplane-agent"

# Until setup_tracing() runs, this tracer hands out no-op spans, so tests need no setup.
tracer = trace.get_tracer(TRACER_NAME)


class OwnSpansOnly(SimpleSpanProcessor):
    """Export only spans made by our tracer; drop those from instrumented libraries."""

    def on_end(self, span):
        scope = span.instrumentation_scope
        if scope is not None and scope.name == TRACER_NAME:
            super().on_end(span)


def setup_tracing(path=TRACE_FILE) -> TracerProvider:
    """Append every finished span to `path`. Call once, before the first request."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    exporter = ConsoleSpanExporter(
        out=open(path, "a", encoding="utf-8"),
        formatter=lambda span: span.to_json(indent=None) + "\n",  # one span per line
    )
    provider = TracerProvider(resource=Resource.create({"service.name": "paperplane-agent"}))
    provider.add_span_processor(OwnSpansOnly(exporter))  # export as each of our spans ends
    trace.set_tracer_provider(provider)
    return provider
