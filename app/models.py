from __future__ import annotations

SOURCE_SITE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS source_sites (
    code VARCHAR(64) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    base_url VARCHAR(512) NOT NULL,
    events_path VARCHAR(512) NOT NULL,
    notes TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS source_sites_set_updated_at ON source_sites;
CREATE TRIGGER source_sites_set_updated_at
BEFORE UPDATE ON source_sites
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
""".strip()
