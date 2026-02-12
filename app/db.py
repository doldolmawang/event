from __future__ import annotations

import logging
import os
import shutil
import subprocess

logger = logging.getLogger(__name__)


def get_psql_env() -> dict[str, str]:
    """Return environment variables used by psql."""
    env = os.environ.copy()
    env.setdefault("PGHOST", "localhost")
    env.setdefault("PGPORT", "5432")
    env.setdefault("PGUSER", "postgres")
    env.setdefault("PGPASSWORD", "postgres")
    env.setdefault("PGDATABASE", "event_mvp")
    return env


def run_psql_sql(sql: str) -> subprocess.CompletedProcess[str]:
    """Execute SQL through psql and raise on error."""
    if shutil.which("psql") is None:
        raise RuntimeError("psql command is not installed. Install PostgreSQL client tools first.")

    env = get_psql_env()
    cmd = ["psql", "-v", "ON_ERROR_STOP=1", "-X", "-q"]
    logger.debug("Executing SQL via psql", extra={"command": " ".join(cmd)})
    return subprocess.run(
        cmd,
        input=sql,
        text=True,
        capture_output=True,
        check=True,
        env=env,
    )
