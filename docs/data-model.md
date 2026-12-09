# Data Model

## `sources`

The catalog is the reviewed registry. It stores a stable source ID, display name, publisher name, URL, and whether scheduled probes are enabled. Configuration-only fields such as allowlisted hosts, timeout, response-size limit, and stale threshold are retained in the version-controlled JSON catalog.

## `observations`

An immutable row represents one probe attempt:

| Field | Meaning |
|---|---|
| `source_id` | Stable identifier from the catalog |
| `checked_at` | UTC timestamp when the probe started |
| `outcome` | `ok`, `http_error`, `network_error`, `redirect_rejected`, or `too_large` |
| `http_status` | HTTP status, if a response was received |
| `elapsed_ms` | Measured probe duration |
| `content_type` | Response Content-Type header |
| `response_bytes` | Number of bytes read, where known |
| `response_sha256` | SHA-256 digest when the complete bounded body was read |
| `last_modified` | Publisher-provided HTTP header, if present |
| `etag` | Publisher-provided entity tag, if present |
| `final_url` | Final in-allowlist URL after redirects |
| `error_code` | Stable machine-readable error class |

The response body is intentionally excluded. No user identifiers, credentials, cookies, or authorization headers are collected.
