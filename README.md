# CTI Source Observatory

**A reproducible observatory for measuring the operational behaviour of public cyber threat intelligence sources.**

[![CI](https://github.com/mukhtarprov1-hue/cti-source-observatory/actions/workflows/ci.yml/badge.svg)](https://github.com/mukhtarprov1-hue/cti-source-observatory/actions/workflows/ci.yml)

CTI Source Observatory measures what a public security-information endpoint does when it is probed: whether it responds, how long a bounded request takes, how often the observed response changes, and whether publisher-provided HTTP update metadata is available.

It is deliberately **not** a publisher credibility score, threat-actor attribution engine, crawler, or general-purpose CTI aggregator.

## Why this exists

Security teams and researchers depend on public advisories, vulnerability catalogs, threat-research feeds, and structured datasets. Operational monitoring can tell us whether those endpoints were reachable from a particular measurement environment and preserve a digest of the bytes observed. It cannot, by itself, tell us whether a published claim is true or whether different publications independently corroborate one another.

This project makes that boundary explicit and provides a small, reproducible measurement tool that can be independently reviewed and extended.

## Current status

**Experimental v0.1.0.** The first release provides:

- A versioned JSON catalog for explicitly reviewed public HTTPS sources.
- Strict hostname allowlisting and redirect restrictions.
- Request timeouts and response-size limits.
- SQLite storage for immutable probe metadata.
- SHA-256 digests for complete bounded responses (response bodies are not retained).
- Descriptive availability and latency summaries.
- Transparent Markdown and JSON snapshots.
- Offline unit tests and CI.

The starter source catalog is a proposed set of endpoints. A source is not considered live-verified merely because it appears in the catalog. Run the probe and preserve the measurement window before drawing conclusions.

## Quick start

Requires Python 3.11 or later.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

python -m pip install -e ".[dev]"
cti-observe validate
cti-observe init
cti-observe probe --workers 3
cti-observe report --format markdown --output reports/latest.md
cti-observe report --format json --output reports/latest.json
```

Probe one configured source:

```bash
cti-observe probe --source cisa-kev
```

The commands make outbound HTTPS requests only when `probe` is run. `validate`, `init`, and `report` can run offline.

## Example output

The repository contains `examples/synthetic-observations.json`, a small **synthetic** fixture used to illustrate report fields. It is not a record of live measurements and must never be cited as one.

## Measurement boundaries

| Metric | What it means | What it does not mean |
|---|---|---|
| Observed availability | Share of recorded probes that returned a bounded 2xx response | Global uptime or publisher quality |
| Response latency | Time measured by this probe environment | Performance for every network or user |
| Response digest changes | Adjacent successful response hashes differ | A meaningful intelligence update or greater accuracy |
| HTTP `Last-Modified` age | Age of a parseable publisher-provided header | Actual age of every article or dataset entry |
| Evidence digest | Reproducible hash of bytes received | Publisher authenticity or truth of content |

See [Methodology](docs/methodology.md), [Research Protocol](docs/research-protocol.md), [Data Model](docs/data-model.md), and [Security](docs/security.md).

## Source policy

Only public endpoints explicitly listed in `config/sources.json` are eligible. The probe:

- Uses HTTPS.
- Enforces exact host allowlists, including on redirects.
- Applies timeouts and byte limits.
- Does not crawl outbound links.
- Does not execute feed content.
- Does not store response bodies, cookies, credentials, or user information.

Review applicable source terms and access policies before enabling scheduled probes. The initial catalog is not an endorsement of any publisher.

## Research roadmap

1. Validate the source catalog and run a 30-day pilot with a frozen protocol.
2. Add a documented observation-window exporter and missing-interval accounting.
3. Add source-class analysis with uncertainty reporting.
4. Add a reproducible public report pipeline after operational and legal review.
5. Evaluate independent corroboration only as a separate research problem, with explicit syndication and source-dependence handling.

No comparative results or scientific findings are claimed until the study is run and reviewed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). CI is offline by design; live probes must not be part of pull-request tests.

## Citation

See [CITATION.cff](CITATION.cff). When citing results, include the exact software commit, catalog commit, measurement window, cadence, and observing environment.

## Author

**Mukhtar Alawady** — Cybersecurity & Networks Graduate, interested in security engineering, evidence provenance, and reproducible open-source research.

## License

MIT. See [LICENSE](LICENSE).
