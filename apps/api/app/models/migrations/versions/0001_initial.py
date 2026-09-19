"""Initial schema — mirrors app/models/entities.py (§47-49, §87).

Revision: 0001_initial. Applied with `alembic upgrade head` (prod).
Demo mode uses the JSON store and never runs migrations.
"""

revision = "0001_initial"
down_revision = None

TABLES = {
    "ui_pages": [
        "id VARCHAR(64) PRIMARY KEY",
        "source VARCHAR(32)",
        "url TEXT",
        "title VARCHAR(256)",
        "description TEXT",
        "framework VARCHAR(32)",
        "css_framework VARCHAR(32)",
        "license VARCHAR(32)",
        "repository_id VARCHAR(64)",
        "screenshot_url TEXT",
        "mobile_screenshot_url TEXT",
        "dom_hash VARCHAR(64)",
        "visual_fingerprint VARCHAR(64)",
        "style_fingerprint JSONB",
        "layout_fingerprint VARCHAR(128)",
        "analysis JSONB",
        "created_at TIMESTAMPTZ DEFAULT now()",
        "updated_at TIMESTAMPTZ DEFAULT now()",
    ],
    "ui_components": [
        "id VARCHAR(64) PRIMARY KEY",
        "page_id VARCHAR(64) REFERENCES ui_pages(id)",
        "component_type VARCHAR(64)",
        "bbox JSONB",
        "screenshot_url TEXT",
        "dom_selector TEXT",
        "semantic_description TEXT",
        "style_tokens JSONB",
    ],
    "repositories": [
        "id VARCHAR(64) PRIMARY KEY",
        "owner VARCHAR(128)",
        "name VARCHAR(128)",
        "stars INTEGER DEFAULT 0",
        "forks INTEGER DEFAULT 0",
        "license VARCHAR(32)",
        "language VARCHAR(32)",
        "framework VARCHAR(32)",
        "url TEXT",
    ],
    "search_queries": [
        "id VARCHAR(64) PRIMARY KEY",
        "mode VARCHAR(16)",
        "query_text TEXT",
        "image_hash VARCHAR(64)",
        "latency_ms DOUBLE PRECISION",
    ],
    "search_feedback": [
        "id SERIAL PRIMARY KEY",
        "query_id VARCHAR(64)",
        "candidate_id VARCHAR(64)",
        "clicked BOOLEAN DEFAULT FALSE",
        "saved BOOLEAN DEFAULT FALSE",
        "copied BOOLEAN DEFAULT FALSE",
        "liked BOOLEAN",
    ],
    "collections": ["id VARCHAR(64) PRIMARY KEY", "name VARCHAR(128)", "items JSONB DEFAULT '[]'"],
}

INDEXES = [
    "CREATE INDEX IF NOT EXISTS ix_pages_source ON ui_pages(source)",
    "CREATE INDEX IF NOT EXISTS ix_pages_framework ON ui_pages(framework)",
    "CREATE INDEX IF NOT EXISTS ix_pages_dom ON ui_pages(dom_hash)",
    "CREATE INDEX IF NOT EXISTS ix_components_page ON ui_components(page_id)",
    "CREATE INDEX IF NOT EXISTS ix_components_type ON ui_components(component_type)",
    "CREATE INDEX IF NOT EXISTS ix_repos_owner ON repositories(owner)",
    "CREATE INDEX IF NOT EXISTS ix_feedback_query ON search_feedback(query_id)",
]


def upgrade(conn) -> None:  # conn: SQLAlchemy Connection
    for table, cols in TABLES.items():
        conn.exec_driver_sql(f"CREATE TABLE IF NOT EXISTS {table} ({', '.join(cols)})")
    for stmt in INDEXES:
        conn.exec_driver_sql(stmt)


def downgrade(conn) -> None:
    for table in reversed(list(TABLES)):
        conn.exec_driver_sql(f"DROP TABLE IF EXISTS {table}")
