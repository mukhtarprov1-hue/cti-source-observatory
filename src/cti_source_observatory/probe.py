"""Bounded HTTPS probes that record metadata and a response digest, not content."""

from __future__ import annotations

import hashlib
import time
from datetime import datetime, timezone
from urllib.parse import urljoin, urlsplit

import httpx

from .models import Observation, SourceDefinition

_REDIRECTS = {301, 302, 303, 307, 308}
_USER_AGENT = "CTI-Source-Observatory/0.1 (+https://github.com/mukhtarprov1-hue/cti-source-observatory)"


def _allowed_destination(url: str, source: SourceDefinition) -> bool:
    parsed = urlsplit(url)
    return (
        parsed.scheme == "https"
        and parsed.hostname is not None
        and parsed.hostname.rstrip(".").lower() in source.allowed_hosts
        and parsed.username is None
        and parsed.password is None
        and parsed.port in (None, 443)
    )


def probe_source(
    source: SourceDefinition,
    *,
    transport: httpx.BaseTransport | None = None,
    checked_at: str | None = None,
) -> Observation:
    """Probe one configured source; redirects remain inside its explicit host allowlist."""
    started = time.monotonic()
    timestamp = checked_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    url = source.url
    status_code: int | None = None
    response_headers: httpx.Headers | None = None
    body = b""

    try:
        with httpx.Client(
            transport=transport,
            follow_redirects=False,
            timeout=source.timeout_seconds,
            headers={
                "User-Agent": _USER_AGENT,
                "Accept": "application/json, application/atom+xml, application/rss+xml, "
                "application/xml, text/xml, */*;q=0.5",
            },
        ) as client:
            for redirect_count in range(4):
                if not _allowed_destination(url, source):
                    elapsed = int((time.monotonic() - started) * 1000)
                    return Observation(
                        source.source_id, timestamp, "redirect_rejected", status_code, elapsed,
                        None, None, None, None, None, None, "destination_not_allowlisted",
                    )
                with client.stream("GET", url) as response:
                    status_code = response.status_code
                    response_headers = response.headers
                    if status_code in _REDIRECTS:
                        location = response.headers.get("location")
                        if not location or redirect_count == 3:
                            elapsed = int((time.monotonic() - started) * 1000)
                            return Observation(
                                source.source_id, timestamp, "redirect_rejected", status_code,
                                elapsed, response.headers.get("content-type"), None, None,
                                response.headers.get("last-modified"), response.headers.get("etag"),
                                str(response.url), "redirect_limit_or_missing_location",
                            )
                        url = urljoin(str(response.url), location)
                        continue
                    if status_code < 200 or status_code >= 300:
                        elapsed = int((time.monotonic() - started) * 1000)
                        return Observation(
                            source.source_id, timestamp, "http_error", status_code, elapsed,
                            response.headers.get("content-type"), None, None,
                            response.headers.get("last-modified"), response.headers.get("etag"),
                            str(response.url), f"http_{status_code}",
                        )
                    for chunk in response.iter_bytes():
                        body += chunk
                        if len(body) > source.max_response_bytes:
                            elapsed = int((time.monotonic() - started) * 1000)
                            return Observation(
                                source.source_id, timestamp, "too_large", status_code, elapsed,
                                response.headers.get("content-type"), len(body), None,
                                response.headers.get("last-modified"), response.headers.get("etag"),
                                str(response.url), "response_limit_exceeded",
                            )
                    break
            else:
                raise httpx.RequestError("redirect loop")
    except httpx.TimeoutException:
        elapsed = int((time.monotonic() - started) * 1000)
        return Observation(
            source.source_id, timestamp, "network_error", status_code, elapsed,
            None, None, None, None, None, None, "timeout",
        )
    except httpx.RequestError:
        elapsed = int((time.monotonic() - started) * 1000)
        return Observation(
            source.source_id, timestamp, "network_error", status_code, elapsed,
            None, None, None, None, None, None, "request_error",
        )

    elapsed = int((time.monotonic() - started) * 1000)
    assert response_headers is not None
    return Observation(
        source.source_id,
        timestamp,
        "ok",
        status_code,
        elapsed,
        response_headers.get("content-type"),
        len(body),
        hashlib.sha256(body).hexdigest(),
        response_headers.get("last-modified"),
        response_headers.get("etag"),
        str(response.url),
        None,
    )
