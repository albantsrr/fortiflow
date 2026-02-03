---
name: database-migration
description: Create and manage FortiFlow database migrations with automatic SQLite/PostgreSQL compatibility. Use when adding database columns, creating tables, modifying schema, adding indexes, migrating data, or troubleshooting SQLite vs PostgreSQL syntax differences. Handles automatic database type detection, idempotent operations, error handling, and testing workflows for both development (SQLite) and production (PostgreSQL) environments.
---

# Database Migration

Create, test, and deploy database schema changes with automatic SQLite/PostgreSQL compatibility for FortiFlow.

## Quick Start

### Generate New Migration

```bash
# Interactive migration generator
python .claude/skills/database-migration/scripts/generate-migration.py \
  --type add_column \
  --name add_user_bio

# Available types: add_column, create_table, add_index
```

Script will prompt for details (table name, column type, etc.) and generate a ready-to-use migration script in `backend/scripts/`.

### Test Migration (Dev SQLite)

```bash
# Test on SQLite dev database (creates backup first)
python .claude/skills/database-migration/scripts/test-migration.py \
  backend/scripts/migrate_add_user_bio.py
```

Auto-creates backup before applying migration. Restores on failure.

### Deploy to Production

Migrations run automatically during backend deployment:

```bash
# Use backend-deploy skill
.claude/skills/backend-deploy/scripts/deploy.sh
```

Or manually on VPS:

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker exec fortiflow_backend python scripts/migrate_add_user_bio.py
```

## Architecture

**Development:** SQLite (`backend/fortiflow.db`)
**Production:** PostgreSQL on VPS (72.61.166.22)

**Key Challenge:** SQLite and PostgreSQL have different syntax for:
- Primary keys (AUTOINCREMENT vs SERIAL)
- Boolean defaults (0/1 vs FALSE/TRUE)
- ALTER TABLE (limited vs full IF NOT EXISTS support)

This skill abstracts these differences automatically.

## Common Tasks

### Add Single Column

```bash
# Generate migration
python scripts/generate-migration.py --type add_column --name add_user_bio

# Edit generated script to customize column type/constraints
# Test on SQLite
python scripts/test-migration.py backend/scripts/migrate_add_user_bio.py

# Deploy (runs automatically during backend deploy)
```

### Create New Table

```bash
# Generate migration
python scripts/generate-migration.py --type create_table --name create_notifications

# Edit to add columns, foreign keys, constraints
# Test on SQLite
python scripts/test-migration.py backend/scripts/migrate_add_notifications.py

# Deploy
```

### Add Index

```bash
# Generate migration
python scripts/generate-migration.py --type add_index --name index_users_email

# Test and deploy
```

### Manual Migration (Custom Logic)

For complex migrations (data transformations, multiple tables):

1. Copy template:
```bash
cp .claude/skills/database-migration/assets/migration-template.py \
   backend/scripts/migrate_custom.py
```

2. Edit script with custom logic

3. Test with test-migration.py

4. Deploy via backend-deploy skill

## Migration Patterns

For copy-paste ready code examples, see:
- **[migration-patterns.md](references/migration-patterns.md)** - Common patterns with code
  - Add column(s)
  - Create table with foreign keys
  - Add indexes
  - Data migration
  - Join tables (many-to-many)

For SQLite vs PostgreSQL syntax differences, see:
- **[sqlite-vs-postgresql.md](references/sqlite-vs-postgresql.md)** - Complete syntax guide
  - Auto-increment IDs
  - Boolean values
  - ALTER TABLE limitations
  - Type mappings
  - Quick reference table

## Scripts

### generate-migration.py

Interactive generator for common migration types.

**Usage:**
```bash
python scripts/generate-migration.py --type [TYPE] --name [NAME]
```

**Types:**
- `add_column` - Add column(s) to existing table
- `create_table` - Create new table with relationships
- `add_index` - Add index to column

**Output:** Ready-to-use migration script with auto-detection

### test-migration.py

Test migration on SQLite dev database with automatic backup/restore.

**Usage:**
```bash
python scripts/test-migration.py backend/scripts/migrate_xxx.py
```

**Process:**
1. Creates timestamped backup of `backend/fortiflow.db`
2. Runs migration script
3. Shows output and results
4. On failure: auto-restores backup

## Migration Best Practices

### 1. Always Test on SQLite First

PostgreSQL is more permissive than SQLite. If it works on SQLite, it works on PostgreSQL.

```bash
# Test locally
python scripts/test-migration.py backend/scripts/migrate_xxx.py

# Inspect results
sqlite3 backend/fortiflow.db ".schema table_name"

# Test app
cd frontend && npm run dev
```

### 2. Make Migrations Idempotent

Use `IF NOT EXISTS` or try/catch patterns so migrations can run multiple times safely.

**Good:**
```python
CREATE TABLE IF NOT EXISTS users (...)
CREATE INDEX IF NOT EXISTS ix_users_email ON users(email)
```

**SQLite ALTER TABLE:**
```python
try:
    db.execute(text("ALTER TABLE users ADD COLUMN bio TEXT"))
except Exception as e:
    if "duplicate column" in str(e).lower():
        pass  # Already exists
```

### 3. Use Database Detection

Always detect database type and branch logic:

```python
db_url = str(engine.url)
is_sqlite = db_url.startswith("sqlite")

if is_sqlite:
    # SQLite syntax
else:
    # PostgreSQL syntax
```

### 4. Log Clearly

Use structured logging with emojis for readability:

```python
logger.info("Step 1: Adding column...")
logger.info("✓ Column added")
```

### 5. Handle Errors Gracefully

Rollback on failure, keep database consistent:

```python
try:
    # Migration steps
    db.commit()
except Exception as e:
    logger.error(f"Failed: {e}")
    db.rollback()
    raise
```

## Workflow Integration

### With Backend Deploy

Migrations in `backend/scripts/migrate_*.py` run automatically during deployment:

1. Backend deploy creates DB backup
2. Docker container restarts
3. Migrations run on PostgreSQL
4. Health check verifies success
5. On failure: rollback available

### Manual Execution

Run specific migration on production:

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker exec fortiflow_backend python scripts/migrate_xxx.py
```

## Troubleshooting

### "duplicate column" Error

**Cause:** Column already exists
**Fix:** Migration already ran successfully, safe to ignore

### "no such table" Error

**Cause:** Table doesn't exist yet
**Fix:** Check if dependent migrations ran first

### PostgreSQL Works but SQLite Fails

**Cause:** Using PostgreSQL-only syntax
**Fix:** Check [sqlite-vs-postgresql.md](references/sqlite-vs-postgresql.md) for compatible syntax

### ALTER TABLE Fails on SQLite

**Cause:** SQLite doesn't support IF NOT EXISTS in ALTER TABLE
**Fix:** Use try/catch pattern (see migration-patterns.md)

## Database Schema Conventions

FortiFlow uses **French field names** in database/backend:

- `nom` (name)
- `duree` (duration)
- `code_map` (map code)
- `tips` (tips)

Frontend uses English everywhere.

When adding columns, follow existing naming conventions in the table.

## Assets

- **[migration-template.py](assets/migration-template.py)** - Boilerplate template
  - Complete structure with imports, logging, error handling
  - Multi-step pattern with database detection
  - Ready to customize for complex migrations

## Quick Reference

| Task | Command |
|------|---------|
| Generate migration | `python scripts/generate-migration.py --type TYPE --name NAME` |
| Test on SQLite | `python scripts/test-migration.py backend/scripts/migrate_xxx.py` |
| Deploy to prod | Use backend-deploy skill or manual SSH |
| Check schema | `sqlite3 backend/fortiflow.db ".schema TABLE"` |
| View patterns | See [migration-patterns.md](references/migration-patterns.md) |
| Syntax guide | See [sqlite-vs-postgresql.md](references/sqlite-vs-postgresql.md) |

## Examples

### Add Column

```bash
python scripts/generate-migration.py --type add_column --name add_user_bio
# Prompts: table=users, column=bio, type=TEXT
python scripts/test-migration.py backend/scripts/migrate_add_user_bio.py
```

### Create Table

```bash
python scripts/generate-migration.py --type create_table --name create_notifications
# Edit generated script to add columns
python scripts/test-migration.py backend/scripts/migrate_add_notifications.py
```

### Custom Data Migration

```bash
cp assets/migration-template.py backend/scripts/migrate_custom.py
# Edit with custom logic
python scripts/test-migration.py backend/scripts/migrate_custom.py
```
