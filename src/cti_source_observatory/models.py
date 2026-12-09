"""Typed domain models used by the observatory."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class SourceDefinition:
    source_id: str
    name: str
    publisher: str
    url: str
    allowed_hosts: tuple[str, ...]
    enabled: bool = True
    timeout_seconds: float = 20.0
    max_response_bytes: int = 1_500_000
    stale_after_hours: float | None = None
    notes: str = ""


@dataclass(frozen=True, slots=True)
class Observation:
    source_id: str
    checked_at: str
    outcome: str
    http_status: int | None
    elapsed_ms: int
    content_type: str | None
    response_bytes: int | None
    response_sha256: str | None
    last_modified: str | None
    etag: str | None
    final_url: str | None
    error_code: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
