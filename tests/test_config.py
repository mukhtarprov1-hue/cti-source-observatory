import json

import pytest

from cti_source_observatory.config import ConfigError, load_sources


def _write_catalog(tmp_path, source):
    path = tmp_path / "sources.json"
    path.write_text(json.dumps({"schema_version": 1, "sources": [source]}), encoding="utf-8")
    return path


def test_loads_valid_source(tmp_path):
    source = {
        "id": "example-feed",
        "name": "Example",
        "publisher": "Example Publisher",
        "url": "https://feeds.example.org/security.xml",
        "allowed_hosts": ["feeds.example.org"],
        "enabled": True,
        "timeout_seconds": 10,
        "max_response_bytes": 8192,
    }
    loaded = load_sources(_write_catalog(tmp_path, source))
    assert len(loaded) == 1
    assert loaded[0].source_id == "example-feed"
    assert loaded[0].allowed_hosts == ("feeds.example.org",)


@pytest.mark.parametrize(
    "url,hosts",
    [
        ("http://feeds.example.org/feed.xml", ["feeds.example.org"]),
        ("https://127.0.0.1/internal", ["127.0.0.1"]),
        ("https://evil.example.net/feed.xml", ["feeds.example.org"]),
        ("https://user:pass@feeds.example.org/feed.xml", ["feeds.example.org"]),
    ],
)
def test_rejects_unsafe_urls(tmp_path, url, hosts):
    source = {
        "id": "example-feed",
        "url": url,
        "allowed_hosts": hosts,
        "enabled": True,
    }
    with pytest.raises(ConfigError):
        load_sources(_write_catalog(tmp_path, source))


def test_rejects_non_object_catalog_root(tmp_path):
    path = tmp_path / "sources.json"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ConfigError, match="root must be a JSON object"):
        load_sources(path)
