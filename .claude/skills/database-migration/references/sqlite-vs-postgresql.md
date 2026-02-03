# SQLite vs PostgreSQL: Migration Syntax Guide

This guide covers the key differences between SQLite (dev) and PostgreSQL (production) for FortiFlow database migrations.

## Table of Contents

- [Auto-incrementing Primary Keys](#auto-incrementing-primary-keys)
- [Boolean Values](#boolean-values)
- [ALTER TABLE Limitations](#alter-table-limitations)
- [Column Constraints](#column-constraints)
- [IF NOT EXISTS Support](#if-not-exists-support)
- [Data Types](#data-types)
- [Timestamps](#timestamps)
- [Foreign Keys](#foreign-keys)
- [Indexes](#indexes)

## Auto-incrementing Primary Keys

**SQLite:**
```sql
id INTEGER PRIMARY KEY AUTOINCREMENT
```

**PostgreSQL:**
```sql
id SERIAL PRIMARY KEY
```

**Migration pattern:**
```python
if is_sqlite:
    db.execute(text("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ...
        )
    """))
else:
    db.execute(text("""
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            ...
        )
    """))
```

## Boolean Values

**SQLite:**
- Uses INTEGER (0 = false, 1 = true)
- Default values: `DEFAULT 0` or `DEFAULT 1`

**PostgreSQL:**
- Native BOOLEAN type
- Default values: `DEFAULT FALSE` or `DEFAULT TRUE`

**Migration pattern:**
```python
if is_sqlite:
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN is_active BOOLEAN DEFAULT 0
    """))
else:
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN is_active BOOLEAN DEFAULT FALSE
    """))
```

## ALTER TABLE Limitations

### Adding Single Column

**SQLite:**
- Does NOT support `IF NOT EXISTS` in ALTER TABLE
- Must use try/catch pattern

**PostgreSQL:**
- Supports `IF NOT EXISTS`
- Supports adding multiple columns at once

**Migration pattern:**
```python
if is_sqlite:
    try:
        db.execute(text("ALTER TABLE users ADD COLUMN bio TEXT"))
        db.commit()
    except Exception as e:
        if "duplicate column" in str(e).lower():
            logger.info("Column already exists, skipping")
            db.rollback()
        else:
            raise
else:
    db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS bio TEXT"))
    db.commit()
```

### Adding Multiple Columns

**SQLite:**
- Must add columns one by one
- Each in separate ALTER TABLE statement

**PostgreSQL:**
- Can add multiple columns in single statement

**Migration pattern:**
```python
if is_sqlite:
    # Add columns one by one
    for column in [
        "ALTER TABLE users ADD COLUMN bio TEXT",
        "ALTER TABLE users ADD COLUMN avatar_url TEXT"
    ]:
        try:
            db.execute(text(column))
            db.commit()
        except Exception as e:
            if "duplicate column" in str(e).lower():
                db.rollback()
            else:
                raise
else:
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN IF NOT EXISTS bio TEXT,
        ADD COLUMN IF NOT EXISTS avatar_url TEXT
    """))
    db.commit()
```

## Column Constraints

**SQLite:**
- Limited ALTER TABLE support
- Cannot add constraints to existing columns
- Cannot drop columns (before SQLite 3.35.0)

**PostgreSQL:**
- Full ALTER TABLE support
- Can modify constraints
- Can drop columns easily

**Recommendation:** Design schema carefully upfront for SQLite compatibility.

## IF NOT EXISTS Support

**CREATE TABLE:**
- ✓ SQLite: Supported
- ✓ PostgreSQL: Supported

**ALTER TABLE:**
- ✗ SQLite: NOT supported
- ✓ PostgreSQL: Supported

**CREATE INDEX:**
- ✓ SQLite: Supported
- ✓ PostgreSQL: Supported

**Pattern:**
```python
# CREATE TABLE - works everywhere
db.execute(text("CREATE TABLE IF NOT EXISTS users (...)"))

# CREATE INDEX - works everywhere
db.execute(text("CREATE INDEX IF NOT EXISTS ix_users_email ON users(email)"))

# ALTER TABLE - needs branching
if is_sqlite:
    try:
        db.execute(text("ALTER TABLE users ADD COLUMN bio TEXT"))
    except:
        pass  # Already exists
else:
    db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS bio TEXT"))
```

## Data Types

### Common Types

| Type | SQLite | PostgreSQL |
|------|--------|------------|
| Integer | INTEGER | INTEGER or SERIAL |
| Text | TEXT or VARCHAR | VARCHAR or TEXT |
| Float | REAL | REAL or FLOAT |
| Boolean | BOOLEAN (stored as 0/1) | BOOLEAN |
| Date/Time | TIMESTAMP or DATETIME | TIMESTAMP |
| Binary | BLOB | BYTEA |

### Best Practices

Use these type names for compatibility:
- `INTEGER` - Works in both
- `VARCHAR` - Works in both
- `TEXT` - Works in both
- `BOOLEAN` - Works in both (mind the defaults)
- `TIMESTAMP` - Works in both

## Timestamps

**SQLite:**
```sql
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

**PostgreSQL:**
```sql
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

Both support `CURRENT_TIMESTAMP` - no branching needed!

**Updating timestamps:**
```python
# Works in both
db.execute(text("""
    UPDATE users
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = :id
"""), {"id": user_id})
```

## Foreign Keys

**SQLite:**
- Foreign keys must be enabled: `PRAGMA foreign_keys = ON`
- Enabled by default in FortiFlow (see database.py)

**PostgreSQL:**
- Foreign keys always enabled

**Migration pattern (same for both):**
```python
db.execute(text("""
    CREATE TABLE routines (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        ...
    )
"""))
```

**Note:** Use same syntax for foreign keys - it works in both!

## Indexes

**Creating indexes:**
```python
# Works in both databases
db.execute(text("""
    CREATE INDEX IF NOT EXISTS ix_users_email
    ON users(email)
"""))
```

**Unique indexes:**
```python
# Works in both databases
db.execute(text("""
    CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email
    ON users(email)
"""))
```

**Multi-column indexes:**
```python
# Works in both databases
db.execute(text("""
    CREATE INDEX IF NOT EXISTS ix_routines_user_public
    ON routines(user_id, is_public)
"""))
```

## Detection Pattern

Always detect database type at migration start:

```python
def run_migration():
    db = SessionLocal()

    # Detect database type
    db_url = str(engine.url)
    is_sqlite = db_url.startswith("sqlite")
    logger.info(f"Detected database: {'SQLite' if is_sqlite else 'PostgreSQL'}")

    # Use is_sqlite to branch logic
    if is_sqlite:
        # SQLite-specific code
    else:
        # PostgreSQL-specific code
```

## Quick Reference Cheatsheet

| Feature | SQLite | PostgreSQL | Need Branch? |
|---------|--------|------------|--------------|
| CREATE TABLE IF NOT EXISTS | ✓ | ✓ | No |
| ALTER TABLE IF NOT EXISTS | ✗ | ✓ | Yes |
| CREATE INDEX IF NOT EXISTS | ✓ | ✓ | No |
| Primary key | INTEGER AUTOINCREMENT | SERIAL | Yes |
| Boolean defaults | 0/1 | FALSE/TRUE | Yes |
| Multiple columns in ALTER | ✗ | ✓ | Yes |
| CURRENT_TIMESTAMP | ✓ | ✓ | No |
| Foreign keys | ✓ (enable pragma) | ✓ | No |
| VARCHAR/TEXT | ✓ | ✓ | No |

## Common Pitfalls

1. **Forgetting to branch on ALTER TABLE**
   - PostgreSQL will silently ignore duplicate columns with IF NOT EXISTS
   - SQLite will error without try/catch

2. **Using wrong boolean defaults**
   - SQLite: Use `0` and `1`
   - PostgreSQL: Use `FALSE` and `TRUE`

3. **Assuming ALTER TABLE works like PostgreSQL**
   - SQLite has very limited ALTER TABLE support
   - Always check SQLite documentation first

4. **Not testing on SQLite before deploying**
   - PostgreSQL is more permissive
   - Always test migrations on SQLite dev first
