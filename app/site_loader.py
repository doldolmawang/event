from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

HARD_BLOCKED_DOMAINS = {
    "instagram.com",
    "facebook.com",
    "blog.naver.com",
}


@dataclass(frozen=True)
class SiteRecord:
    code: str
    name: str
    base_url: str
    events_path: str
    notes: str | None = None


def _is_hard_blocked_domain(base_url: str) -> bool:
    host = (urlparse(base_url).hostname or "").lower()
    return host in HARD_BLOCKED_DOMAINS or any(host.endswith(f".{domain}") for domain in HARD_BLOCKED_DOMAINS)


def load_sites_yaml(file_path: str | Path) -> list[SiteRecord]:
    """Load site definitions from a strict MVP YAML shape."""
    lines = Path(file_path).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "sites:":
        raise ValueError("Invalid YAML format. First line must be 'sites:'")

    items: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    for raw in lines[1:]:
        line = raw.rstrip()
        if not line.strip():
            continue

        if line.startswith("  - "):
            if current:
                items.append(current)
            current = {}
            content = line[4:]
            if content:
                key, value = _parse_kv(content)
                current[key] = value
            continue

        if line.startswith("    ") and current is not None:
            key, value = _parse_kv(line.strip())
            current[key] = value
            continue

        raise ValueError(f"Invalid YAML line: {line}")

    if current:
        items.append(current)

    records: list[SiteRecord] = []
    for index, item in enumerate(items):
        code = item.get("code", "").strip()
        name = item.get("name", "").strip()
        base_url = item.get("base_url", "").strip()
        events_path = item.get("events_path", "").strip()
        notes = item.get("notes", "").strip() or None

        if not all([code, name, base_url, events_path]):
            raise ValueError(f"sites[{index}] missing required field(s)")
        if _is_hard_blocked_domain(base_url):
            raise ValueError(f"sites[{index}] uses blocked SNS domain: {base_url}")

        records.append(
            SiteRecord(
                code=code,
                name=name,
                base_url=base_url,
                events_path=events_path,
                notes=notes,
            )
        )

    return records


def _parse_kv(text: str) -> tuple[str, str]:
    if ":" not in text:
        raise ValueError(f"Invalid key/value pair: {text}")
    key, value = text.split(":", 1)
    return key.strip(), value.strip()
