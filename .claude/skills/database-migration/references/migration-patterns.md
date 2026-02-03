# Common Migration Patterns

Ready-to-use code patterns for FortiFlow database migrations with automatic SQLite/PostgreSQL compatibility.

## Table of Contents

- [Add Single Column](#add-single-column)
- [Add Multiple Columns](#add-multiple-columns)
- [Create New Table](#create-new-table)
- [Create Table with Foreign Keys](#create-table-with-foreign-keys)
- [Add Indexes](#add-indexes)
- [Create Join Table (Many-to-Many)](#create-join-table-many-to-many)
- [Data Migration](#data-migration)
- [Add Column with Data Population](#add-column-with-data-population)

## Add Single Column

```python
# Add a nullable text column
logger.info("Adding bio column to users table...")

if is_sqlite:
    try:
        db.execute(text("""
            ALTER TABLE users
            ADD COLUMN bio TEXT
        """))
        db.commit()
        logger.info("✓ Added bio column")
    except Exception as e:
        if "duplicate column" in str(e).lower():
            logger.info("  bio column already exists, skipping")
            db.rollback()
        else:
            raise
else:
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN IF NOT EXISTS bio TEXT;
    """))
    db.commit()
    logger.info("✓ Users table updated")
```

### With Default Value

```python
# Add column with default value
logger.info("Adding language column to users table...")

if is_sqlite:
    try:
        db.execute(text("""
            ALTER TABLE users
            ADD COLUMN language VARCHAR DEFAULT 'en'
        """))
        db.commit()
        logger.info("✓ Added language column")
    except Exception as e:
        if "duplicate column" in str(e).lower():
            logger.info("  language column already exists, skipping")
            db.rollback()
        else:
            raise
else:
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN IF NOT EXISTS language VARCHAR DEFAULT 'en';
    """))
    db.commit()
    logger.info("✓ Users table updated")
```

### Boolean Column

```python
# Add boolean column
logger.info("Adding is_verified column to users table...")

if is_sqlite:
    try:
        db.execute(text("""
            ALTER TABLE users
            ADD COLUMN is_verified BOOLEAN DEFAULT 0
        """))
        db.commit()
        logger.info("✓ Added is_verified column")
    except Exception as e:
        if "duplicate column" in str(e).lower():
            logger.info("  is_verified column already exists, skipping")
            db.rollback()
        else:
            raise
else:
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE;
    """))
    db.commit()
    logger.info("✓ Users table updated")
```

## Add Multiple Columns

```python
# Add multiple columns at once
logger.info("Adding verification columns to users table...")

if is_sqlite:
    # SQLite requires one column at a time
    columns = [
        ("is_verified", "BOOLEAN DEFAULT 0"),
        ("verification_token", "TEXT"),
        ("verification_sent_at", "TIMESTAMP")
    ]

    for col_name, col_type in columns:
        try:
            db.execute(text(f"""
                ALTER TABLE users
                ADD COLUMN {col_name} {col_type}
            """))
            db.commit()
            logger.info(f"✓ Added {col_name} column")
        except Exception as e:
            if "duplicate column" in str(e).lower():
                logger.info(f"  {col_name} column already exists, skipping")
                db.rollback()
            else:
                raise
else:
    # PostgreSQL can add multiple at once
    db.execute(text("""
        ALTER TABLE users
        ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE,
        ADD COLUMN IF NOT EXISTS verification_token TEXT,
        ADD COLUMN IF NOT EXISTS verification_sent_at TIMESTAMP;
    """))
    db.commit()
    logger.info("✓ Users table updated with all verification columns")
```

## Create New Table

```python
# Create a new table
logger.info("Creating notifications table...")

if is_sqlite:
    db.execute(text("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title VARCHAR NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
else:
    db.execute(text("""
        CREATE TABLE IF NOT EXISTS notifications (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title VARCHAR NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))

db.commit()
logger.info("✓ Notifications table created")
```

## Create Table with Foreign Keys

```python
# Create table with multiple foreign keys
logger.info("Creating routine_sessions table...")

if is_sqlite:
    db.execute(text("""
        CREATE TABLE IF NOT EXISTS routine_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            routine_id INTEGER NOT NULL REFERENCES routines(id) ON DELETE CASCADE,
            started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            total_duration INTEGER,
            completed BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
else:
    db.execute(text("""
        CREATE TABLE IF NOT EXISTS routine_sessions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            routine_id INTEGER NOT NULL REFERENCES routines(id) ON DELETE CASCADE,
            started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            total_duration INTEGER,
            completed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))

db.commit()
logger.info("✓ Routine_sessions table created")
```

## Add Indexes

### Single Column Index

```python
# Add index on single column
logger.info("Creating index on users.email...")

db.execute(text("""
    CREATE INDEX IF NOT EXISTS ix_users_email
    ON users(email)
"""))
db.commit()
logger.info("✓ Index created on users.email")
```

### Unique Index

```python
# Add unique index
logger.info("Creating unique index on users.email...")

db.execute(text("""
    CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email_unique
    ON users(email)
"""))
db.commit()
logger.info("✓ Unique index created on users.email")
```

### Multi-Column Index

```python
# Add composite index
logger.info("Creating composite index on routines...")

db.execute(text("""
    CREATE INDEX IF NOT EXISTS ix_routines_user_public
    ON routines(user_id, is_public)
"""))
db.commit()
logger.info("✓ Composite index created on routines")
```

### Multiple Indexes

```python
# Add multiple indexes for a table
logger.info("Creating indexes on subscriptions table...")

indexes = [
    ("ix_subscriptions_id", "subscriptions", "id"),
    ("ix_subscriptions_user_id", "subscriptions", "user_id"),
    ("ix_subscriptions_stripe_customer_id", "subscriptions", "stripe_customer_id")
]

for index_name, table_name, column_name in indexes:
    db.execute(text(f"""
        CREATE INDEX IF NOT EXISTS {index_name}
        ON {table_name}({column_name})
    """))

db.commit()
logger.info("✓ All indexes created on subscriptions table")
```

## Create Join Table (Many-to-Many)

```python
# Create join table for many-to-many relationship
logger.info("Creating routine_tags join table...")

db.execute(text("""
    CREATE TABLE IF NOT EXISTS routine_tags (
        routine_id INTEGER NOT NULL REFERENCES routines(id) ON DELETE CASCADE,
        tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
        PRIMARY KEY (routine_id, tag_id)
    );
"""))
db.commit()
logger.info("✓ Routine_tags join table created")

# Add indexes for performance
logger.info("Creating indexes on routine_tags...")
db.execute(text("""
    CREATE INDEX IF NOT EXISTS ix_routine_tags_routine_id
    ON routine_tags(routine_id)
"""))
db.execute(text("""
    CREATE INDEX IF NOT EXISTS ix_routine_tags_tag_id
    ON routine_tags(tag_id)
"""))
db.commit()
logger.info("✓ Indexes created on routine_tags")
```

## Data Migration

### Populate New Column from Existing Data

```python
# Populate new column based on existing data
logger.info("Populating author_name from username...")

db.execute(text("""
    UPDATE routines
    SET author_name = (
        SELECT username FROM users WHERE users.id = routines.user_id
    )
    WHERE author_name IS NULL;
"""))
db.commit()

# Get count of updated rows
result = db.execute(text("SELECT COUNT(*) FROM routines WHERE author_name IS NOT NULL"))
count = result.scalar()
logger.info(f"✓ Populated author_name for {count} routines")
```

### Set Default Values for Existing Rows

```python
# Set default value for existing rows
logger.info("Setting default language for existing users...")

db.execute(text("""
    UPDATE users
    SET language = 'en'
    WHERE language IS NULL;
"""))
db.commit()

result = db.execute(text("SELECT COUNT(*) FROM users WHERE language = 'en'"))
count = result.scalar()
logger.info(f"✓ Set default language for {count} users")
```

### Copy Data to New Table

```python
# Copy data from old table to new table
logger.info("Migrating data to new subscriptions table...")

db.execute(text("""
    INSERT INTO subscriptions (user_id, subscription_status, created_at, updated_at)
    SELECT id, 'free', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
    FROM users
    WHERE id NOT IN (SELECT user_id FROM subscriptions);
"""))
db.commit()

result = db.execute(text("SELECT COUNT(*) FROM subscriptions"))
count = result.scalar()
logger.info(f"✓ Created {count} subscription records")
```

## Add Column with Data Population

```python
# Add column and populate it in one migration
logger.info("Adding and populating author_name column...")

# Step 1: Add column
if is_sqlite:
    try:
        db.execute(text("""
            ALTER TABLE routines
            ADD COLUMN author_name VARCHAR
        """))
        db.commit()
        logger.info("✓ Added author_name column")
    except Exception as e:
        if "duplicate column" in str(e).lower():
            logger.info("  author_name column already exists, skipping")
            db.rollback()
        else:
            raise
else:
    db.execute(text("""
        ALTER TABLE routines
        ADD COLUMN IF NOT EXISTS author_name VARCHAR;
    """))
    db.commit()
    logger.info("✓ Routines table updated")

# Step 2: Populate from existing data
logger.info("Populating author_name from user data...")
db.execute(text("""
    UPDATE routines
    SET author_name = (
        SELECT username FROM users WHERE users.id = routines.user_id
    )
    WHERE author_name IS NULL;
"""))
db.commit()

result = db.execute(text("SELECT COUNT(*) FROM routines WHERE author_name IS NOT NULL"))
count = result.scalar()
logger.info(f"✓ Populated author_name for {count} routines")
```

## Complete Example: Complex Migration

```python
def run_migration():
    """Example: Add notifications feature with full table and relationships"""
    db = SessionLocal()

    try:
        logger.info("Starting migration: Add notifications feature")

        # Detect database type
        db_url = str(engine.url)
        is_sqlite = db_url.startswith("sqlite")
        logger.info(f"Detected database: {'SQLite' if is_sqlite else 'PostgreSQL'}")

        # Step 1: Create notifications table
        logger.info("Step 1: Creating notifications table")
        if is_sqlite:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    title VARCHAR NOT NULL,
                    message TEXT NOT NULL,
                    is_read BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
        else:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS notifications (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    title VARCHAR NOT NULL,
                    message TEXT NOT NULL,
                    is_read BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
        db.commit()
        logger.info("✓ Notifications table created")

        # Step 2: Add indexes
        logger.info("Step 2: Creating indexes")
        db.execute(text("CREATE INDEX IF NOT EXISTS ix_notifications_user_id ON notifications(user_id)"))
        db.execute(text("CREATE INDEX IF NOT EXISTS ix_notifications_is_read ON notifications(is_read)"))
        db.commit()
        logger.info("✓ Indexes created")

        # Step 3: Add notification preferences to users
        logger.info("Step 3: Adding notification preferences to users")
        if is_sqlite:
            try:
                db.execute(text("ALTER TABLE users ADD COLUMN notify_email BOOLEAN DEFAULT 1"))
                db.commit()
            except Exception as e:
                if "duplicate column" in str(e).lower():
                    db.rollback()
                else:
                    raise
        else:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS notify_email BOOLEAN DEFAULT TRUE"))
            db.commit()
        logger.info("✓ User notification preferences added")

        logger.info("=" * 60)
        logger.info("Migration completed successfully! ✓")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()
```
