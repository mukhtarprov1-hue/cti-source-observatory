"""Configuration loading and strict endpoint validation."""

from __future__ import annotations

import ipaddress
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from .models import SourceDefinition


class ConfigError(ValueError):
    """Raised when the source catalog is malformed or unsafe."""


_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")


def _validate_https_url(url: str, allowed_hosts: tuple[str, ...], source_id: str) -> None:
    parsed = urlsplit(url)
    if parsed.scheme != "https":
        raise ConfigError(f"{source_id}: only HTTPS source URLs are allowed")
    if not parsed.hostname or parsed.username or parsed.password:
        raise ConfigError(f"{source_id}: URL must include a host and no embedded credentials")
    if parsed.port not in (None, 443):
        raise ConfigError(f"{source_id}: custom URL ports are not allowed")
    host = parsed.hostname.rstrip(".").lower()
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and not ip.is_global:
        raise ConfigError(f"{source_id}: non-public IP destinations are not allowed")
    normalized_allowed = {item.rstrip(".").lower() for item in allowed_hosts}
    if host not in normalized_allowed:
        raise ConfigError(f"{source_id}: URL host is not present in allowed_hosts")
    if parsed.fragment:
        raise ConfigError(f"{source_id}: URL fragments are not allowed")


def load_sources(path: str | Path) -> list[SourceDefinition]:
    """Load and validate a JSON source catalog."""
    catalog_path = Path(path)
    try:
        payload = json.loads(catalog_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"Cannot read source catalog: {catalog_path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in source catalog: {exc}") from exc

    if not isinstance(payload, dict):
        raise ConfigError("The source catalog root must be a JSON object")
    if payload.get("schema_version") != 1:
        raise ConfigError("Unsupported or missing schema_version; expected 1")
    raw_sources = payload.get("sources")
    if not isinstance(raw_sources, list) or not raw_sources:
        raise ConfigError("The catalog must contain a non-empty 'sources' array")

    sources: list[SourceDefinition] = []
    seen: set[str] = set()
    for item in raw_sources:
        if not isinstance(item, dict):
            raise ConfigError("Every source catalog entry must be a JSON object")
        source_id = str(item.get("id", "")).strip()
        if not _ID_RE.fullmatch(source_id):
            raise ConfigError(f"Invalid source id: {source_id!r}")
        if source_id in seen:
            raise ConfigError(f"Duplicate source id: {source_id}")
        seen.add(source_id)

        hosts = item.get("allowed_hosts")
        if not isinstance(hosts, list) or not hosts or any(not isinstance(h, str) or not h for h in hosts):
            raise ConfigError(f"{source_id}: allowed_hosts must be a non-empty string array")
        allowed_hosts = tuple(h.rstrip(".").lower() for h in hosts)
        url = str(item.get("url", "")).strip()
        _validate_https_url(url, allowed_hosts, source_id)

        timeout = float(item.get("timeout_seconds", 20))
        max_bytes = int(item.get("max_response_bytes", 1_500_000))
        stale = item.get("stale_after_hours")
        stale_hours = float(stale) if stale is not None else None
        if not 1 <= timeout <= 60:
            raise ConfigError(f"{source_id}: timeout_seconds must be between 1 and 60")
        if not 1_024 <= max_bytes <= 5_000_000:
            raise ConfigError(f"{source_id}: max_response_bytes must be between 1024 and 5000000")
        if stale_hours is not None and not 1 <= stale_hours <= 8_760:
            raise ConfigError(f"{source_id}: stale_after_hours must be between 1 and 8760")

        sources.append(
            SourceDefinition(
                source_id=source_id,
                name=str(item.get("name", source_id)).strip(),
                publisher=str(item.get("publisher", "Unknown publisher")).strip(),
                url=url,
                allowed_hosts=allowed_hosts,
                enabled=bool(item.get("enabled", True)),
                timeout_seconds=timeout,
                max_response_bytes=max_bytes,
                stale_after_hours=stale_hours,
                notes=str(item.get("notes", "")).strip(),
            )
        )
    return sources
