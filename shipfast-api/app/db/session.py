from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.config import settings


def _connect() -> sqlite3.Connection:
	conn = sqlite3.connect(settings.database_path)
	conn.row_factory = sqlite3.Row
	conn.execute("PRAGMA journal_mode=WAL")
	return conn


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
	conn = _connect()
	try:
		yield conn
		conn.commit()
	finally:
		conn.close()


def init_db() -> None:
	Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
	with get_db() as conn:
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS users (
				id TEXT PRIMARY KEY,
				github_user_id TEXT UNIQUE NOT NULL,
				username TEXT NOT NULL,
				created_at TEXT NOT NULL
			)
			"""
		)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS oauth_device_sessions (
				device_code TEXT PRIMARY KEY,
				user_code TEXT NOT NULL,
				verification_uri TEXT NOT NULL,
				verification_uri_complete TEXT,
				interval_seconds INTEGER NOT NULL,
				expires_at INTEGER NOT NULL,
				consumed INTEGER NOT NULL DEFAULT 0,
				created_at TEXT NOT NULL
			)
			"""
		)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS deployments (
				id TEXT PRIMARY KEY,
				owner_id TEXT NOT NULL,
				framework TEXT NOT NULL,
				dependency_file TEXT NOT NULL,
				status TEXT NOT NULL,
				public_url TEXT,
				image_tag TEXT,
				container_name TEXT,
				host_port INTEGER,
				workdir TEXT NOT NULL,
				created_at TEXT NOT NULL,
				updated_at TEXT NOT NULL
			)
			"""
		)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS deployment_logs (
				id INTEGER PRIMARY KEY AUTOINCREMENT,
				deployment_id TEXT NOT NULL,
				line TEXT NOT NULL,
				created_at TEXT NOT NULL
			)
			"""
		)
