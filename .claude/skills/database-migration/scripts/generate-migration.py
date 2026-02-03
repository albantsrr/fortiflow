#!/usr/bin/env python3
"""
Generate a database migration script with automatic SQLite/PostgreSQL compatibility.

Usage:
    python generate-migration.py --type [add_column|create_table|add_index] --name migration_name

Examples:
    python generate-migration.py --type add_column --name add_user_bio
    python generate-migration.py --type create_table --name create_notifications
    python generate-migration.py --type add_index --name index_user_email
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime


MIGRATION_TEMPLATE = '''#!/usr/bin/env python3
"""
{description}

Generated: {timestamp}
Usage: python scripts/{filename}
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
        logger.info("Starting migration: {migration_name}")

        # Detect database type
        db_url = str(engine.url)
        is_sqlite = db_url.startswith("sqlite")
        logger.info(f"Detected database: {{'SQLite' if is_sqlite else 'PostgreSQL'}}")

        {migration_code}

        logger.info("=" * 60)
        logger.info("Migration completed successfully! ✓")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Migration failed: {{e}}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    try:
        run_migration()
    except Exception as e:
        logger.error(f"Failed to run migration: {{e}}")
        sys.exit(1)
'''


ADD_COLUMN_CODE = '''# Add column to {table_name}
        logger.info("Adding {column_name} column to {table_name}...")

        if is_sqlite:
            # SQLite doesn't support IF NOT EXISTS in ALTER TABLE
            try:
                db.execute(text("""
                    ALTER TABLE {table_name}
                    ADD COLUMN {column_name} {column_type}
                """))
                db.commit()
                logger.info("✓ Added {column_name} column")
            except Exception as e:
                if "duplicate column" in str(e).lower():
                    logger.info("  {column_name} column already exists, skipping")
                    db.rollback()
                else:
                    raise
        else:
            # PostgreSQL supports IF NOT EXISTS
            db.execute(text("""
                ALTER TABLE {table_name}
                ADD COLUMN IF NOT EXISTS {column_name} {column_type};
            """))
            db.commit()
            logger.info("✓ {table_name} table updated")'''


CREATE_TABLE_CODE = '''# Create {table_name} table
        logger.info("Creating {table_name} table...")

        if is_sqlite:
            # SQLite uses INTEGER PRIMARY KEY AUTOINCREMENT and 0/1 for BOOLEAN
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    -- Add your columns here
                    -- Example: name VARCHAR NOT NULL,
                    -- Example: is_active BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
        else:
            # PostgreSQL uses SERIAL and TRUE/FALSE for BOOLEAN
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id SERIAL PRIMARY KEY,
                    -- Add your columns here
                    -- Example: name VARCHAR NOT NULL,
                    -- Example: is_active BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
        db.commit()
        logger.info("✓ {table_name} table created")'''


ADD_INDEX_CODE = '''# Add index to {table_name}
        logger.info("Creating index on {table_name}...")

        db.execute(text("""
            CREATE INDEX IF NOT EXISTS ix_{table_name}_{column_name}
            ON {table_name}({column_name})
        """))
        db.commit()
        logger.info("✓ Index created on {table_name}.{column_name}")'''


def generate_add_column_migration(args):
    """Generate migration to add a column"""
    table_name = input("Table name: ")
    column_name = input("Column name: ")
    column_type = input("Column type (e.g., VARCHAR, INTEGER, BOOLEAN): ")

    migration_code = ADD_COLUMN_CODE.format(
        table_name=table_name,
        column_name=column_name,
        column_type=column_type
    )

    return {
        "description": f"Add {column_name} column to {table_name} table",
        "code": migration_code
    }


def generate_create_table_migration(args):
    """Generate migration to create a table"""
    table_name = input("Table name: ")

    migration_code = CREATE_TABLE_CODE.format(table_name=table_name)

    return {
        "description": f"Create {table_name} table",
        "code": migration_code
    }


def generate_add_index_migration(args):
    """Generate migration to add an index"""
    table_name = input("Table name: ")
    column_name = input("Column name to index: ")

    migration_code = ADD_INDEX_CODE.format(
        table_name=table_name,
        column_name=column_name
    )

    return {
        "description": f"Add index on {table_name}.{column_name}",
        "code": migration_code
    }


GENERATORS = {
    "add_column": generate_add_column_migration,
    "create_table": generate_create_table_migration,
    "add_index": generate_add_index_migration,
}


def main():
    parser = argparse.ArgumentParser(description="Generate database migration scripts")
    parser.add_argument("--type", required=True, choices=GENERATORS.keys(),
                       help="Type of migration to generate")
    parser.add_argument("--name", required=True,
                       help="Migration name (e.g., add_user_bio)")
    parser.add_argument("--output-dir", default="backend/scripts",
                       help="Output directory for migration script")

    args = parser.parse_args()

    # Generate migration content
    generator = GENERATORS[args.type]
    result = generator(args)

    # Create filename
    filename = f"migrate_{args.name}.py"

    # Fill template
    migration_script = MIGRATION_TEMPLATE.format(
        description=result["description"],
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        filename=filename,
        migration_name=args.name,
        migration_code=result["code"]
    )

    # Write to file
    output_path = Path(args.output_dir) / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(migration_script)
    output_path.chmod(0o755)  # Make executable

    print(f"✓ Generated migration script: {output_path}")
    print(f"\nNext steps:")
    print(f"1. Edit the script to customize the migration")
    print(f"2. Test on SQLite dev: python {output_path}")
    print(f"3. Deploy to production: Will run automatically during backend deploy")


if __name__ == "__main__":
    main()
