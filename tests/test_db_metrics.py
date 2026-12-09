from datetime import datetime, timezone

from cti_source_observatory.db import initialize, list_observations, save_observation, sync_sources
from cti_source_observatory.metrics import summarize_observations
from cti_source_observatory.models import Observation, SourceDefinition


def test_database_persists_observations(tmp_path):
    db = tmp_path / "test.sqlite3"
    source = SourceDefinition("sample-feed", "Sample", "Publisher", "https://example.org/feed", ("example.org",))
    initialize(db)
    sync_sources(db, [source])
    save_observation(db, Observation(
        "sample-feed", "2026-12-10T00:00:00+00:00", "ok", 200, 42,
        "application/rss+xml", 100, "a" * 64, None, None,
        "https://example.org/feed", None,
    ))
    rows = list_observations(db)
    assert len(rows) == 1
    assert rows[0]["response_sha256"] == "a" * 64


def test_metrics_are_descriptive_and_handle_empty_history():
    assert summarize_observations([])["availability_percent"] is None
    rows = [
        {"outcome": "ok", "elapsed_ms": 100, "response_sha256": "a", "checked_at": "1", "last_modified": None},
        {"outcome": "http_error", "elapsed_ms": 20, "response_sha256": None, "checked_at": "2", "last_modified": None},
        {"outcome": "ok", "elapsed_ms": 200, "response_sha256": "b", "checked_at": "3", "last_modified": None},
    ]
    metrics = summarize_observations(rows, now=datetime(2026, 12, 10, tzinfo=timezone.utc))
    assert metrics["checks_total"] == 3
    assert metrics["checks_successful"] == 2
    assert metrics["availability_percent"] == 66.67
    assert metrics["latency_mean_ms"] == 150
    assert metrics["observed_content_changes"] == 1
    assert metrics["publisher_last_modified_status"] == "unknown"
