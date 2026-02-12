from __future__ import annotations

import os


def get_database_url() -> str:
    """Return database URL for the local PostgreSQL instance."""
    return os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/event_mvp")
