# Measurement Methodology

## Purpose

The observatory measures operational properties of configured public cyber threat intelligence (CTI) and vulnerability-information endpoints. It does **not** rank publishers by truthfulness, research quality, independence, or trustworthiness.

## Unit of observation

A single observation is one bounded HTTPS `GET` request to a reviewed catalog entry at a recorded UTC timestamp. Each observation records the outcome, HTTP status (when available), elapsed time, content type, response byte count (when fully read), SHA-256 digest (when fully read), `Last-Modified`, `ETag`, and final URL.

Response bodies are not persisted. The digest supports later comparison of the bytes observed by the probe; it does not authenticate the publisher or prove that the content is true.

## Metrics

- **Observed availability** = successful probes / all recorded probes in the selected window. A successful probe currently means an HTTP response in the 2xx range whose body was read within the configured size limit.
- **Latency** = elapsed wall-clock time for the completed probe, summarized as mean, p50, and p95 for successful probes.
- **Observed content changes** = count of adjacent successful response digests that differ in the stored sequence. Changes are expected for dynamic feeds and are not inherently positive or negative.
- **Publisher Last-Modified age** = elapsed time from the latest observed HTTP `Last-Modified` value to report generation. This is reported only when the header parses; it is not substituted with the probe timestamp or an article publication date.

## Important interpretation limits

1. Results describe this probe's network location, timing, user agent, and configured request limits.
2. A failed probe does not prove a source is globally unavailable. Rate limiting, geolocation, transient routing, or upstream protection can affect the result.
3. A successful response does not prove completeness, authenticity, accuracy, or relevance.
4. A response digest provides integrity comparison for the observed bytes, not publisher identity or cryptographic provenance from the publisher.
5. A missing or stale `Last-Modified` header is reported as unknown, not as evidence that the publisher has stopped updating.
6. A collection of syndicated articles is not automatically a collection of independent corroborating sources.
7. The source list is a starter catalog, not an endorsement. Each endpoint and its terms must be reviewed before operational use.

## Reproducibility

Every report should state its generation time, source catalog version or commit, observation window, probe cadence, and observing region. Raw response bodies are intentionally not stored by default. Researchers who require archived content must design a separate lawful retention process with source-specific terms and a documented privacy review.
