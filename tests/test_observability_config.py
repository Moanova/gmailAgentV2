import importlib


def test_observability_runtime_is_installed() -> None:
    from mistralai.extra.observability import get_telemetry_tracer

    importlib.import_module("mistralai_capabilities.observability")
    importlib.import_module("opentelemetry.sdk.trace")
    assert callable(get_telemetry_tracer)


def test_client_side_redaction_strips_pii_and_secrets_before_export() -> None:
    """B6: the exporter the app installs (RedactingSpanExporter, core/tracing.py) redacts
    PII/secrets client-side, by default, before any span leaves the process."""
    from mistralai.extra.observability import RedactingSpanExporter
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

    memory = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(RedactingSpanExporter(memory)))
    tracer = provider.get_tracer("test")
    with tracer.start_as_current_span(
        "run",
        attributes={
            "gen_ai.input.messages": "message de jean.dupont@example.com",
            "http.request.header.authorization": "Bearer sk-abc123abc123abc123abc1",
            "http.route": "/api/runs",
        },
    ):
        pass
    provider.force_flush()

    spans = memory.get_finished_spans()
    assert len(spans) == 1
    attrs = dict(spans[0].attributes)
    assert "jean.dupont@example.com" not in attrs["gen_ai.input.messages"]
    assert "sk-abc123abc123abc123abc1" not in attrs["http.request.header.authorization"]
    assert attrs["gen_ai.input.messages"].count("[REDACTED]") == 1
    assert attrs["http.route"] == "/api/runs"  # les attributs non sensibles passent intacts
