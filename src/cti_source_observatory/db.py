"""SQLite persistence for source definitions and immutable probe observations."""

from __future__ import annotations

import os
import sqlite3

from .models import Observation, SourceDefinition


_SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    publisher TEXT NOT NULL,
    url TEXT NOT NULL,
    enabled INTEGER NOT NULL CHECK (enabled IN (0, 1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS observations (
    observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    checked_at TEXT NOT NULL,
    outcome TEXT NOT NULL CHECK (outcome IN ('ok', 'http_error', 'network_error', 'redirect_rejected', 'too_large')),
    http_status INTEGER,
    elapsed_ms INTEGER NOT NULL CHECK (elapsed_ms >= 0),
    content_type TEXT,
    response_bytes INTEGER,
    response_sha256 TEXT,
    last_modified TEXT,
    etag TEXT,
    final_url TEXT,
    error_code TEXT,
    UNIQUE(source_id, checked_at)
);
CREATE INDEX IF NOT EXISTS idx_observations_source_time
    ON observations(source_id, checked_at DESC);
"""


def connect(db_path: str | os.PathLike[str]) -> sqlite3.Connection:
    path = os.fspath(db_path)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize(db_path: str | os.PathLike[str]) -> None:
    with connect(db_path) as connection:
        connection.executescript(_SCHEMA)


def sync_sources(db_path: str | os.PathLike[str], sources: list[SourceDefinition]) -> None:
    with connect(db_path) as connection:
        connection.executemany(
            """INSERT INTO sources(source_id, name, publisher, url, enabled)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(source_id) DO UPDATE SET
                 name=excluded.name, publisher=excluded.publisher,
                 url=excluded.url, enabled=excluded.enabled,
                 updated_at=CURRENT_TIMESTAMP""",
            [
                (s.source_id, s.name, s.publisher, s.url, int(s.enabled))
                for s in sources
            ],
        )


def save_observation(db_path: str | os.PathLike[str], observation: Observation) -> None:
    with connect(db_path) as connection:
        connection.execute(
            """INSERT INTO observations(
                 source_id, checked_at, outcome, http_status, elapsed_ms,
                 content_type, response_bytes, response_sha256, last_modified,
                 etag, final_url, error_code
               ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                observation.source_id,
                observation.checked_at,
                observation.outcome,
                observation.http_status,
                observation.elapsed_ms,
                observation.content_type,
                observation.response_bytes,
                observation.response_sha256,
                observation.last_modified,
                observation.etag,
                observation.final_url,
                observation.error_code,
            ),
        )


def list_observations(
    db_path: str | os.PathLike[str], source_id: str | None = None
) -> list[dict]:
    query = """SELECT source_id, checked_at, outcome, http_status, elapsed_ms,
                      content_type, response_bytes, response_sha256, last_modified,
                      etag, final_url, error_code
               FROM observations"""
    params: tuple = ()
    if source_id:
        query += " WHERE source_id = ?"
        params = (source_id,)
    query += " ORDER BY source_id, checked_at ASC, observation_id ASC"
    with connect(db_path) as connection:
        return [dict(row) for row in connection.execute(query, params).fetchall()]
