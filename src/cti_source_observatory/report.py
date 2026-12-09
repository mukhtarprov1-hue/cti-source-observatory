"""JSON and Markdown report generation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .metrics import summarize_observations


def build_report(sources: list[dict], observations: list[dict]) -> dict:
    grouped: dict[str, list[dict]] = {source["source_id"]: [] for source in sources}
    for row in observations:
        grouped.setdefault(row["source_id"], []).append(row)
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "measurement_scope": "operational_source_observations_only",
        "sources": [
            {
                **source,
                "metrics": summarize_observations(grouped.get(source["source_id"], [])),
            }
            for source in sources
        ],
        "methodology_note": (
            "Availability and latency describe observed probe runs only. They do not measure truthfulness, "
            "research quality, independence, or incident attribution."
        ),
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# CTI Source Observatory — Measurement Snapshot",
        "",
        f"- Generated: `{report['generated_at']}`",
        f"- Scope: `{report['measurement_scope']}`",
        "",
        "| Source | Checks | Availability | Mean latency | Last outcome |",
        "|---|---:|---:|---:|---|",
    ]
    for source in report["sources"]:
        metrics = source["metrics"]
        availability = (
            f"{metrics['availability_percent']:.2f}%"
            if metrics["availability_percent"] is not None else "n/a"
        )
        latency = (
            f"{metrics['latency_mean_ms']:.2f} ms"
            if metrics["latency_mean_ms"] is not None else "n/a"
        )
        lines.append(
            f"| {source['name']} | {metrics['checks_total']} | {availability} | {latency} | "
            f"{metrics['last_outcome'] or 'not probed'} |"
        )
    lines.extend(
        [
            "",
            "> Availability and latency are descriptive measurements of this probe history only. "
            "They are not a credibility, accuracy, or trust score for a publisher.",
            "",
        ]
    )
    return "\n".join(lines)


def write_report(report: dict, output: str | Path, fmt: str) -> None:
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif fmt == "markdown":
        target.write_text(render_markdown(report), encoding="utf-8")
    else:
        raise ValueError(f"Unsupported report format: {fmt}")
