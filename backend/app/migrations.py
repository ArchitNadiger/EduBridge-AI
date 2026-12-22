"""Safe non-destructive schema migration utility compatible with SQLite & PostgreSQL."""
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from .database import Base

# Ordered additive column definitions per existing table so existing data is never dropped.
ADDITIVE_COLUMNS = {
    "students": [
        ("college", "VARCHAR(180) DEFAULT 'Bapuji Institute of Engineering and Technology, Davangere'"),
        ("degree", "VARCHAR(80) DEFAULT 'B.E.'"),
        ("graduation_year", "INTEGER DEFAULT 2027"),
        ("preferred_languages_json", "TEXT DEFAULT '[]'"),
        ("target_roles_json", "TEXT DEFAULT '[]'"),
        ("learning_goals", "TEXT DEFAULT ''"),
        ("proficiency_levels_json", "TEXT DEFAULT '{}'"),
        ("onboarding_completed", "BOOLEAN DEFAULT FALSE"),
        ("level", "INTEGER DEFAULT 1"),
        ("current_streak", "INTEGER DEFAULT 0"),
        ("longest_streak", "INTEGER DEFAULT 0"),
        ("last_activity_date", "VARCHAR(20)"),
        ("is_active", "BOOLEAN DEFAULT TRUE"),
        ("deactivated_at", "TIMESTAMP"),
        ("updated_at", "TIMESTAMP"),
    ],
    "game_challenges": [
        ("is_active", "BOOLEAN DEFAULT TRUE"),
        ("updated_at", "TIMESTAMP"),
    ],
    "learning_resources": [
        ("cost", "VARCHAR(40) DEFAULT 'Free'"),
        ("is_published", "BOOLEAN DEFAULT TRUE"),
        ("updated_at", "TIMESTAMP"),
    ],
    "internship_listings": [
        ("is_published", "BOOLEAN DEFAULT TRUE"),
        ("updated_at", "TIMESTAMP"),
    ],
    "job_listings": [
        ("is_direct", "BOOLEAN DEFAULT FALSE"),
    ],
    "events": [
        ("venue", "VARCHAR(200) DEFAULT ''"),
        ("city", "VARCHAR(80) DEFAULT ''"),
        ("latitude", "FLOAT"),
        ("longitude", "FLOAT"),
        ("end_date", "VARCHAR(40) DEFAULT ''"),
        ("source_note", "VARCHAR(200) DEFAULT ''"),
        ("is_published", "BOOLEAN DEFAULT TRUE"),
        ("is_verified", "BOOLEAN DEFAULT FALSE"),
        ("updated_at", "TIMESTAMP"),
    ],
    "assessment_attempts": [
        ("game_type", "VARCHAR(50) DEFAULT 'knowledge_quest'"),
        ("topic", "VARCHAR(120) DEFAULT ''"),
        ("subtopic", "VARCHAR(120) DEFAULT ''"),
        ("difficulty", "VARCHAR(40) DEFAULT 'Mixed'"),
        ("incorrect_answers", "INTEGER DEFAULT 0"),
        ("accuracy", "FLOAT DEFAULT 0.0"),
        ("time_taken_seconds", "INTEGER DEFAULT 0"),
        ("hints_used", "INTEGER DEFAULT 0"),
        ("completion_status", "VARCHAR(30) DEFAULT 'completed'"),
        ("breakdown_json", "TEXT DEFAULT '[]'"),
    ],
    "learning_roadmaps": [
        ("subject", "VARCHAR(120) DEFAULT 'Career Track'"),
        ("total_topics", "INTEGER DEFAULT 0"),
        ("completed_topics", "INTEGER DEFAULT 0"),
        ("adaptation_reason", "TEXT DEFAULT ''"),
    ],
    "resume_records": [
        ("stored_path", "VARCHAR(300) DEFAULT ''"),
        ("file_size_bytes", "INTEGER DEFAULT 0"),
        ("processing_status", "VARCHAR(40) DEFAULT 'needs_review'"),
        ("parsed_sections_json", "TEXT DEFAULT '{}'"),
        ("ats_feedback_json", "TEXT DEFAULT '[]'"),
        ("error_detail", "TEXT"),
    ],
}

HEAD_REVISION = "0003_admin_portal"


def run_safe_migrations(engine: Engine) -> None:
    """Create new tables and safely add any missing columns without dropping existing data."""
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    with engine.begin() as conn:
        for table_name, columns in ADDITIVE_COLUMNS.items():
            if table_name not in existing_tables:
                continue
            existing_cols = {col["name"] for col in inspector.get_columns(table_name)}
            for col_name, col_ddl in columns:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_ddl}"))

        # Ensure legacy rows receive non-null boolean flags safely
        conn.execute(text("UPDATE students SET is_active = TRUE WHERE is_active IS NULL"))
        conn.execute(text("UPDATE game_challenges SET is_active = TRUE WHERE is_active IS NULL"))
        conn.execute(text("UPDATE learning_resources SET is_published = TRUE WHERE is_published IS NULL"))
        conn.execute(text("UPDATE internship_listings SET is_published = TRUE WHERE is_published IS NULL"))
        conn.execute(text("UPDATE events SET is_published = TRUE WHERE is_published IS NULL"))
        conn.execute(text("UPDATE events SET is_verified = FALSE WHERE is_verified IS NULL"))

        # Keep alembic_version synchronized with Alembic migration history
        if "alembic_version" not in existing_tables:
            conn.execute(text("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL PRIMARY KEY)"))
            conn.execute(text("INSERT INTO alembic_version (version_num) VALUES (:rev)"), {"rev": HEAD_REVISION})
        else:
            row = conn.execute(text("SELECT version_num FROM alembic_version")).fetchone()
            if not row:
                conn.execute(text("INSERT INTO alembic_version (version_num) VALUES (:rev)"), {"rev": HEAD_REVISION})
            elif row[0] != HEAD_REVISION:
                conn.execute(text("UPDATE alembic_version SET version_num = :rev"), {"rev": HEAD_REVISION})
