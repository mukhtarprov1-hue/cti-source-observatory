"""Command-line interface for configuration, probing, and reporting."""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .config import ConfigError, load_sources
from .db import connect, initialize, list_observations, save_observation, sync_sources
from .probe import probe_source
from .report import build_report, write_report


def _sources_from_db(db_path: str) -> list[dict]:
    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT source_id, name, publisher, url, enabled FROM sources ORDER BY source_id"
        ).fetchall()
    return [dict(row) for row in rows]


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cti-observe",
        description="Measure operational properties of configured public CTI sources.",
    )
    parser.add_argument("--config", default="config/sources.json", help="Source catalog JSON path")
    parser.add_argument("--db", default="data/observatory.sqlite3", help="SQLite database path")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Initialize the database and sync source definitions")
    sub.add_parser("validate", help="Validate the source catalog without making network requests")

    probe = sub.add_parser("probe", help="Probe enabled sources and record observations")
    probe.add_argument("--source", dest="source_id", help="Probe only this source id")
    probe.add_argument("--workers", type=int, default=3, help="Concurrent probes (1-4)")

    report = sub.add_parser("report", help="Generate a JSON or Markdown measurement report")
    report.add_argument("--format", choices=("json", "markdown"), default="markdown")
    report.add_argument("--output", default="reports/latest.md")
    report.add_argument("--source", dest="source_id", help="Include only this source id")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    try:
        sources = load_sources(args.config)
        if args.command == "validate":
            print(json.dumps({"valid": True, "sources": len(sources)}, indent=2))
            return 0

        if args.command == "init":
            initialize(args.db)
            sync_sources(args.db, sources)
            print(f"Initialized {args.db} with {len(sources)} source definitions.")
            return 0

        initialize(args.db)
        sync_sources(args.db, sources)

        if args.command == "probe":
            if not 1 <= args.workers <= 4:
                raise ValueError("--workers must be between 1 and 4")
            selected = [
                source for source in sources
                if source.enabled and (not args.source_id or source.source_id == args.source_id)
            ]
            if args.source_id and not selected:
                raise ValueError(f"No enabled source found with id: {args.source_id}")
            outcomes = []
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                futures = {pool.submit(probe_source, source): source for source in selected}
                for future in as_completed(futures):
                    observation = future.result()
                    save_observation(args.db, observation)
                    outcomes.append(observation)
                    print(f"{observation.source_id}: {observation.outcome} ({observation.elapsed_ms} ms)")
            return 0 if all(item.outcome == "ok" for item in outcomes) else 2

        if args.command == "report":
            db_sources = _sources_from_db(args.db)
            if args.source_id:
                db_sources = [s for s in db_sources if s["source_id"] == args.source_id]
                if not db_sources:
                    raise ValueError(f"Unknown source id: {args.source_id}")
            observations = list_observations(args.db, args.source_id)
            report = build_report(db_sources, observations)
            write_report(report, args.output, args.format)
            print(f"Wrote {args.format} report to {args.output}")
            return 0
    except (ConfigError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
