import httpx

from cti_source_observatory.models import SourceDefinition
from cti_source_observatory.probe import probe_source


def _source(max_bytes=4096):
    return SourceDefinition(
        "sample-feed", "Sample", "Publisher", "https://feeds.example.org/feed.xml",
        ("feeds.example.org",), max_response_bytes=max_bytes,
    )


def test_probe_records_hash_and_never_stores_body():
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200, headers={"content-type": "application/rss+xml"}, content=b"<rss>ok</rss>"
        )
    )
    observation = probe_source(_source(), transport=transport, checked_at="2026-12-10T00:00:00+00:00")
    assert observation.outcome == "ok"
    assert observation.response_bytes == len(b"<rss>ok</rss>")
    assert len(observation.response_sha256) == 64
    assert not hasattr(observation, "body")


def test_probe_rejects_redirect_outside_allowlist():
    transport = httpx.MockTransport(
        lambda request: httpx.Response(302, headers={"location": "https://127.0.0.1/admin"})
    )
    observation = probe_source(_source(), transport=transport)
    assert observation.outcome == "redirect_rejected"
    assert observation.error_code == "destination_not_allowlisted"


def test_probe_stops_when_response_exceeds_limit():
    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=b"x" * 5000))
    observation = probe_source(_source(max_bytes=2048), transport=transport)
    assert observation.outcome == "too_large"
    assert observation.response_sha256 is None
