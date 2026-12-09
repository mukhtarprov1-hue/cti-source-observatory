# Contributing

Contributions that improve reproducibility, measurement correctness, safety, or documentation are welcome.

## Before opening a change

1. Open an issue describing the problem or research question.
2. Keep the change narrow and explain its measurement implications.
3. Do not add a source unless its public endpoint, access terms, host allowlist, request limits, and interpretation caveats are documented.
4. Add offline tests. CI must not depend on live third-party endpoints.
5. Never commit response bodies, credentials, tokens, cookies, or private-source data.

## Local checks

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
cti-observe validate
```

## Research integrity

Do not report synthetic fixtures as observed data. Record protocol deviations and preserve the distinction between publisher claims, independent evidence, and operational probe results.
