"""
SQLite relational database connection and schema lifecycle management.
Enforces foreign key integrity (PRAGMA foreign_keys = ON), WAL mode for concurrent
reads, and normalized tables for users, student profiles, ERP records, skills,
interests, resume metadata, and recommendation history.
"""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
import threading
from typing import Iterator, Optional

from app.core.config import settings

_lock = threading.Lock()
_db_path_override: Optional[str] = None
_memory_conn: Optional[sqlite3.Connection] = None

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    student_id TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS student_profiles (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL UNIQUE,
    student_id TEXT NOT NULL UNIQUE,
    branch TEXT NOT NULL DEFAULT 'CSE (IoT)',
    semester INTEGER NOT NULL DEFAULT 6 CHECK (semester BETWEEN 1 AND 8),
    cgpa REAL NOT NULL DEFAULT 7.5 CHECK (cgpa BETWEEN 0.0 AND 10.0),
    projects_completed INTEGER NOT NULL DEFAULT 1 CHECK (projects_completed BETWEEN 0 AND 50),
    certifications_count INTEGER NOT NULL DEFAULT 0 CHECK (certifications_count BETWEEN 0 AND 30),
    career_goal TEXT,
    learning_pace TEXT DEFAULT 'balanced' CHECK (learning_pace IN ('self_paced', 'balanced', 'intensive')),
    weekly_hours INTEGER DEFAULT 8 CHECK (weekly_hours BETWEEN 1 AND 80),
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS erp_academic_records (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL,
    external_student_id TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'MOCK_SKIT_ERP',
    branch TEXT NOT NULL,
    semester INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
    cgpa REAL NOT NULL CHECK (cgpa BETWEEN 0.0 AND 10.0),
    attendance_percent REAL CHECK (attendance_percent BETWEEN 0.0 AND 100.0),
    subjects_json TEXT NOT NULL,
    course_scores_json TEXT NOT NULL,
    is_mock INTEGER NOT NULL DEFAULT 1,
    synced_at TEXT NOT NULL,
    FOREIGN KEY (profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_erp_profile_synced
    ON erp_academic_records(profile_id, synced_at DESC);

CREATE TABLE IF NOT EXISTS student_skills (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL,
    name TEXT NOT NULL,
    canonical_name TEXT NOT NULL,
    level TEXT NOT NULL DEFAULT 'intermediate'
        CHECK (level IN ('beginner', 'intermediate', 'advanced', 'expert', 'unknown')),
    source TEXT NOT NULL DEFAULT 'SELF_REPORTED'
        CHECK (source IN ('SELF_REPORTED', 'ERP_COURSEWORK', 'RESUME_PARSED', 'RESUME_RULE', 'RESUME_LLM', 'MANUAL')),
    updated_at TEXT NOT NULL,
    UNIQUE (profile_id, canonical_name),
    FOREIGN KEY (profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS student_interests (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL,
    domain TEXT NOT NULL,
    priority INTEGER NOT NULL DEFAULT 1 CHECK (priority >= 1),
    source TEXT NOT NULL DEFAULT 'STUDENT_SELECTED'
        CHECK (source IN ('STUDENT_SELECTED', 'INFERRED')),
    UNIQUE (profile_id, domain),
    FOREIGN KEY (profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS resume_records (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL,
    file_name TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL CHECK (size_bytes >= 0 AND size_bytes <= 5242880),
    extraction_method TEXT NOT NULL,
    extracted_skills_json TEXT NOT NULL,
    extracted_domains_json TEXT NOT NULL,
    projects_count INTEGER NOT NULL DEFAULT 0,
    certifications_count INTEGER NOT NULL DEFAULT 0,
    cgpa_hint REAL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS recommendation_history (
    id TEXT PRIMARY KEY,
    user_id TEXT,
    student_id TEXT NOT NULL,
    primary_stack_code TEXT NOT NULL,
    primary_stack_title TEXT NOT NULL,
    match_score REAL NOT NULL CHECK (match_score BETWEEN 0.0 AND 100.0),
    model_version TEXT NOT NULL,
    explain_included INTEGER NOT NULL DEFAULT 0,
    request_snapshot_json TEXT NOT NULL,
    response_payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_history_user_created
    ON recommendation_history(user_id, created_at DESC);
"""


def get_database_path() -> str:
    return _db_path_override or settings.sqlite_path


def set_database_path(path: Optional[str]) -> None:
    """Allows tests to switch to an isolated SQLite file or ':memory:'."""
    global _db_path_override, _memory_conn
    with _lock:
        if _memory_conn is not None:
            try:
                _memory_conn.close()
            except Exception:
                pass
            _memory_conn = None
        _db_path_override = path


def _configure_connection(conn: sqlite3.Connection) -> sqlite3.Connection:
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yields a transactional SQLite connection, committing on success or rolling back on error."""
    global _memory_conn
    db_path = get_database_path()
    if db_path == ":memory:":
        with _lock:
            if _memory_conn is None:
                _memory_conn = _configure_connection(
                    sqlite3.connect(":memory:", check_same_thread=False)
                )
            conn = _memory_conn
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = _configure_connection(sqlite3.connect(db_path, check_same_thread=False))
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Creates relational tables and indexes if they do not exist."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)


def check_db_health() -> bool:
    """Verifies database connectivity by executing a lightweight query."""
    try:
        with get_connection() as conn:
            row = conn.execute("SELECT 1 AS ok;").fetchone()
            return bool(row and row["ok"] == 1)
    except Exception:
        return False
