#!/usr/bin/env python3
"""
Migration: [Brief description of what this migration does]

This script:
1. [First change]
2. [Second change]
3. [Third change]

Usage:
    python scripts/migrate_[name].py
"""

import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import engine, SessionLocal
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_migration():
    """Run the migration"""
    db = SessionLocal()

    try:
        logger.info("Starting migration: [Migration name]")

        # Detect database type
        db_url = str(engine.url)
        is_sqlite = db_url.startswith("sqlite")
        logger.info(f"Detected database: {'SQLite' if is_sqlite else 'PostgreSQL'}")

        # ============================================================
        # Step 1: [First change - e.g., Add column]
        # ============================================================
        logger.info("Step 1: [Description]")

        if is_sqlite:
            # SQLite-specific code
            try:
                db.execute(text("""
                    ALTER TABLE table_name
                    ADD COLUMN column_name TYPE DEFAULT value
                """))
                db.commit()
                logger.info("✓ Added column_name column")
            except Exception as e:
                if "duplicate column" in str(e).lower():
                    logger.info("  column_name already exists, skipping")
                    db.rollback()
                else:
                    raise
        else:
            # PostgreSQL-specific code
            db.execute(text("""
                ALTER TABLE table_name
                ADD COLUMN IF NOT EXISTS column_name TYPE DEFAULT value;
            """))
            db.commit()
            logger.info("✓ Table updated")

        # ============================================================
        # Step 2: [Second change - e.g., Create table]
        # ============================================================
        logger.info("Step 2: [Description]")

        if is_sqlite:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS table_name (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    -- Add columns here
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
        else:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS table_name (
                    id SERIAL PRIMARY KEY,
                    -- Add columns here
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
        db.commit()
        logger.info("✓ Table created")

        # ============================================================
        # Step 3: [Third change - e.g., Add indexes]
        # ============================================================
        logger.info("Step 3: Creating indexes")

        db.execute(text("""
            CREATE INDEX IF NOT EXISTS ix_table_column
            ON table_name(column_name)
        """))
        db.commit()
        logger.info("✓ Indexes created")

        # ============================================================
        # Step 4: [Optional - Data migration]
        # ============================================================
        logger.info("Step 4: Migrating data")

        db.execute(text("""
            UPDATE table_name
            SET column_name = value
            WHERE condition;
        """))
        db.commit()

        result = db.execute(text("SELECT COUNT(*) FROM table_name WHERE condition"))
        count = result.scalar()
        logger.info(f"✓ Updated {count} rows")

        # ============================================================
        # Migration Complete
        # ============================================================
        logger.info("=" * 60)
        logger.info("Migration completed successfully! ✓")
        logger.info("=" * 60)
        logger.info("Summary:")
        logger.info("  - [Change 1]")
        logger.info("  - [Change 2]")
        logger.info("  - [Change 3]")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    try:
        run_migration()
    except Exception as e:
        logger.error(f"Failed to run migration: {e}")
        sys.exit(1)
