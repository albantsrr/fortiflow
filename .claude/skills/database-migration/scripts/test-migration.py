#!/usr/bin/env python3
"""
Test a migration script on a copy of the SQLite database.

This script creates a backup of the database, applies the migration,
and allows you to inspect the results before deploying to production.

Usage:
    python test-migration.py <migration_script.py>

Example:
    python test-migration.py backend/scripts/migrate_add_user_bio.py
"""

import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime


def main():
    if len(sys.argv) != 2:
        print("Usage: python test-migration.py <migration_script.py>")
        sys.exit(1)

    migration_script = Path(sys.argv[1])

    if not migration_script.exists():
        print(f"Error: Migration script not found: {migration_script}")
        sys.exit(1)

    # Find database
    db_path = Path("backend/fortiflow.db")
    if not db_path.exists():
        print(f"Error: Database not found at {db_path}")
        print("Make sure you're running from the project root directory")
        sys.exit(1)

    # Create backup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = Path(f"backend/fortiflow_backup_{timestamp}.db")

    print(f"Creating backup: {backup_path}")
    shutil.copy2(db_path, backup_path)
    print(f"✓ Backup created")

    # Run migration
    print(f"\nRunning migration: {migration_script}")
    print("=" * 60)

    try:
        result = subprocess.run(
            [sys.executable, str(migration_script)],
            capture_output=True,
            text=True,
            check=True
        )

        # Show output
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)

        print("=" * 60)
        print("\n✓ Migration test completed successfully!")
        print(f"\nBackup saved at: {backup_path}")
        print("\nNext steps:")
        print("1. Inspect the database to verify changes")
        print("2. Test your application with the migrated database")
        print("3. If satisfied, deploy to production using backend-deploy skill")
        print(f"4. Delete backup if no longer needed: rm {backup_path}")

    except subprocess.CalledProcessError as e:
        print("=" * 60)
        print(f"\n✗ Migration test failed!")
        print(f"\nError output:")
        if e.stdout:
            print(e.stdout)
        if e.stderr:
            print(e.stderr, file=sys.stderr)

        # Restore backup
        print(f"\nRestoring database from backup...")
        shutil.copy2(backup_path, db_path)
        print(f"✓ Database restored")
        print(f"\nBackup kept at: {backup_path}")

        sys.exit(1)


if __name__ == "__main__":
    main()
