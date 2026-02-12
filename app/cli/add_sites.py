from __future__ import annotations

import argparse
import logging

from app.db import run_psql_sql
from app.models import SOURCE_SITE_TABLE_SQL
from app.site_loader import SiteRecord, load_sites_yaml


def configure_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def _sql_literal(value: str | None) -> str:
    if value is None:
        return "NULL"
    return "'" + value.replace("'", "''") + "'"


def _build_upsert_sql(records: list[SiteRecord]) -> str:
    values = []
    for record in records:
        values.append(
            "(" + ", ".join([
                _sql_literal(record.code),
                _sql_literal(record.name),
                _sql_literal(record.base_url),
                _sql_literal(record.events_path),
                _sql_literal(record.notes),
            ]) + ")"
        )

    values_sql = ",\n".join(values)
    return f"""
BEGIN;
{SOURCE_SITE_TABLE_SQL}
INSERT INTO source_sites (code, name, base_url, events_path, notes)
VALUES
{values_sql}
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    base_url = EXCLUDED.base_url,
    events_path = EXCLUDED.events_path,
    notes = EXCLUDED.notes;
COMMIT;
""".strip()


def upsert_sites(file_path: str) -> int:
    logger = logging.getLogger(__name__)
    records = load_sites_yaml(file_path)
    sql = _build_upsert_sql(records)
    run_psql_sql(sql)
    logger.info("Upsert complete", extra={"count": len(records)})
    return len(records)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Seed source sites from YAML")
    parser.add_argument("--file", required=True, help="Path to sites YAML file")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    configure_logging(args.verbose)
    count = upsert_sites(file_path=args.file)
    print(f"Upserted {count} site(s)")


if __name__ == "__main__":
    main()
