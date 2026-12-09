# Proposed Research Protocol

**Working title:** Measuring Operational Reliability and Provenance Boundaries in Public Cyber Threat Intelligence Sources

**Status:** Protocol draft; no study results are claimed in this repository.

## Research questions

1. How does observed availability vary across a pre-registered set of public CTI and vulnerability-information endpoints?
2. How do response latency and response-change patterns vary across source types?
3. How often can publisher-side update age be observed from HTTP metadata, and how often is it unknown?
4. Which measurement failures arise from the endpoint, client limits, redirects, or the observing network?

## Study design

- Freeze a reviewed source catalog before the measurement window.
- Record the exact source-catalog commit, software commit, probe cadence, UTC start/end, and observing region.
- Begin with a 30-day pilot; do not publish comparative claims until the run has at least 30 days of valid observations and documented missing intervals.
- Use a fixed cadence (proposed: every 6 hours) and avoid aggressive retry loops.
- Keep timeouts, response-size caps, user agent, and redirect policy constant during the primary window.
- Record configuration changes as protocol deviations instead of silently rewriting historical observations.
- Publish aggregate metrics and measurement limitations; never infer incident attribution from feed presence or absence.

## Exclusions

- Authenticated, membership-only, or paywalled feeds.
- Endpoints that disallow automated access under their applicable terms.
- Arbitrary crawling of article links or third-party destinations.
- Any source whose redirect target cannot be kept within its explicit host allowlist.

## Planned analysis

Report per-source and per-source-class availability, latency distributions, digest-change observations, publisher Last-Modified availability, and missingness. Include confidence intervals for availability only after defining a suitable sampling model and accounting for temporal dependence; simple independent-binomial intervals may overstate precision for regularly sampled time series.

## Reporting rule

No ranking or comparative conclusion is released until the measurement window and exclusions are documented. The report must distinguish measured observations, configuration assumptions, and interpretation. No publisher should be described as "reliable" or "unreliable" from these operational metrics alone.
