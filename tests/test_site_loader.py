from __future__ import annotations

from pathlib import Path

import pytest

from app.site_loader import load_sites_yaml


def test_load_sites_yaml_blocks_hard_blocked_domain(tmp_path: Path) -> None:
    config_path = tmp_path / "sites.yaml"
    config_path.write_text(
        """
sites:
  - code: bad
    name: blocked
    base_url: https://instagram.com/acme
    events_path: /event
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="blocked SNS domain"):
        load_sites_yaml(config_path)
