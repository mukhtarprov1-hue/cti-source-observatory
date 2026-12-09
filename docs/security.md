# Security and Safe Operation

- Only explicitly configured HTTPS endpoints are eligible for probing.
- Every source declares exact allowed hostnames. Redirects outside that allowlist are rejected.
- URL credentials and non-standard ports are rejected.
- Private and non-public IP literals are rejected by catalog validation; operators should still review DNS and network policy when self-hosting.
- Requests have per-source timeouts and bounded response sizes.
- The client does not follow feed links, execute content, run scripts, or fetch arbitrary article URLs.
- Response bodies are not stored. A digest is retained only for completed bounded responses.
- The GitHub Actions workflow requests read-only repository permissions and does not use secrets.
- Do not add API keys, cookies, private feeds, or personal data to the public catalog or issue tracker.

## Scope limitation

The current release is an observational measurement tool, not a vulnerability scanner, intrusion tool, incident-attribution engine, or source-authentication system.

## Reporting vulnerabilities

Please use GitHub Security Advisories for sensitive vulnerabilities. Do not open a public issue containing credentials, personal data, or exploitable details.
