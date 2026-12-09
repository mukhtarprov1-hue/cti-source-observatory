"""Transparent descriptive metrics; intentionally not a publisher-credibility score."""

from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from statistics import fmean
from typing import Iterable

_SUCCESS = {"ok"}


def _percentile(values: list[int], percentile: float) -> int | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int((percentile / 100) * len(ordered) + 0.999999) - 1))
    return ordered[index]


def _publisher_age_hours(value: str | None, now: datetime) -> float | None:
    if not value:
        return None
    try:
        published = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    return round(max(0.0, (now - published).total_seconds() / 3600), 2)


def summarize_observations(observations: Iterable[dict], *, now: datetime | None = None) -> dict:
    rows = list(observations)
    clock = now or datetime.now(timezone.utc)
    total = len(rows)
    successes = [row for row in rows if row["outcome"] in _SUCCESS]
    latencies = [int(row["elapsed_ms"]) for row in successes]
    hashes = [row["response_sha256"] for row in successes if row.get("response_sha256")]
    changes = sum(a != b for a, b in zip(hashes, hashes[1:]))
    last = rows[-1] if rows else None
    publisher_age = _publisher_age_hours(last.get("last_modified") if last else None, clock)
    return {
        "checks_total": total,
        "checks_successful": len(successes),
        "checks_failed": total - len(successes),
        "availability_percent": round((len(successes) / total) * 100, 2) if total else None,
        "latency_mean_ms": round(fmean(latencies), 2) if latencies else None,
        "latency_p50_ms": _percentile(latencies, 50),
        "latency_p95_ms": _percentile(latencies, 95),
        "observed_content_changes": changes,
        "publisher_last_modified_age_hours": publisher_age,
        "publisher_last_modified_status": "available" if publisher_age is not None else "unknown",
        "last_check_at": last.get("checked_at") if last else None,
        "last_outcome": last.get("outcome") if last else None,
    }
