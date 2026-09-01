# Database Management Script - Terminal Commands

Quick reference for all database operations available through the terminal.

## Installation & Setup

```bash
# Navigate to project directory
cd F:\GSS\my_fastapi_project

# Ensure all dependencies are installed
pip install -r requirements.txt
```

---

## Basic Commands

### Create All Tables

```bash
python scripts/manage_database.py --create-all
```

**Output:**

```
======================================================================
  Creating All Tables
======================================================================
✓ All tables created successfully!
```

### Drop All Tables (⚠️ Deletes All Data)

```bash
python scripts/manage_database.py --drop-all
```

**Prompts:**

```
⚠️  WARNING: This will delete ALL data! Continue? (yes/no): yes
✓ All tables dropped successfully!
```

### Drop Specific Table

```bash
python scripts/manage_database.py --drop-table documents
```

### Reset Database (Drop All + Recreate)

```bash
python scripts/manage_database.py --reset
```

**Prompts:**

```
⚠️  WARNING: This will DELETE ALL DATA and recreate tables! Continue? (yes/no): yes
ℹ Dropping all tables...
✓ All tables dropped
ℹ Recreating all tables...
✓ All tables recreated successfully!
```

---

## Information & Statistics

### Display Database Information

```bash
python scripts/manage_database.py --info
```

**Shows:**

- Database engine/connection URL
- Total number of tables
- Detailed column information for each table
- Record count per table

**Output Example:**

```
======================================================================
  Database Information
======================================================================

Database Engine: sqlite:///app.db
Total Tables: 6

Tables:

  documents:
    Columns: 15
      - id: INTEGER (NOT NULL)
      - file_name: VARCHAR(255) (NOT NULL)
      - file_type: VARCHAR(50) (NOT NULL)
      - ...
```

### Display Table Statistics

```bash
python scripts/manage_database.py --stats
```

**Shows:**

- Record count for each table
- Total records across all tables
- Visual indicators (✓ for tables with data, ○ for empty)

**Output Example:**

```
======================================================================
  Table Statistics
======================================================================
✓ documents                          10 records
✓ items                              25 records
✓ item_assignments                   15 records
✓ users                               8 records
○ refresh_token_sessions              0 records
--------------------------------------------------
TOTAL                                58 records
```

### List All Database Indexes

```bash
python scripts/manage_database.py --indexes
```

**Shows:**

- All indexes organized by table
- Index names and SQL definitions

**Output Example:**

```
======================================================================
  Database Indexes
======================================================================

documents:
  - idx_documents_created_at
    CREATE INDEX idx_documents_created_at ON documents(created_at)
  - idx_documents_document_category
    CREATE INDEX idx_documents_document_category ON documents(document_category)
  - ...
```

---

## Data Management

### Clear All Data (Keep Table Structure)

```bash
python scripts/manage_database.py --clear-data
```

**Prompts:**

```
⚠️  WARNING: This will DELETE ALL DATA from all tables! Continue? (yes/no): yes
✓ Cleared table: refresh_token_sessions
✓ Cleared table: documents
✓ Cleared table: item_assignments
✓ Cleared table: items
✓ Cleared table: users
✓ Reset auto-increment counters
✓ All data cleared successfully!
```

### Backup Database

```bash
python scripts/manage_database.py --backup
```

**Creates:**

- SQL dump file in `backup/` directory
- Filename: `database_backup_YYYYMMDD_HHMMSS.sql`
- Contains all table definitions and structure

**Output:**

```
======================================================================
  Backing Up Database
======================================================================
✓ Database backed up to: backup/database_backup_20260901_143022.sql (25.50 KB)
```

---

## Advanced Commands

### Run Custom SQL Query

```bash
python scripts/manage_database.py --query "SELECT * FROM users"
```

**Examples:**

Count all users:

```bash
python scripts/manage_database.py --query "SELECT COUNT(*) as total_users FROM users"
```

Get all documents for a specific user:

```bash
python scripts/manage_database.py --query "SELECT * FROM documents WHERE owner_id = 1"
```

Get items by category:

```bash
python scripts/manage_database.py --query "SELECT * FROM items WHERE category = 'electronics'"
```

Get all active assignments:

```bash
python scripts/manage_database.py --query "SELECT * FROM item_assignments WHERE status = 'assigned'"
```

---

## Combined Operations

### Full Database Reset Workflow

```bash
# 1. Backup current database
python scripts/manage_database.py --backup

# 2. Reset database (drop all + recreate)
python scripts/manage_database.py --reset

# 3. Verify new structure
python scripts/manage_database.py --info

# 4. Check statistics
python scripts/manage_database.py --stats
```

### Maintenance Workflow

```bash
# 1. Backup before maintenance
python scripts/manage_database.py --backup

# 2. Clear old data
python scripts/manage_database.py --clear-data

# 3. Verify structure is intact
python scripts/manage_database.py --info

# 4. Check fresh database
python scripts/manage_database.py --stats
```

### Troubleshooting Workflow

```bash
# 1. Check current database state
python scripts/manage_database.py --info

# 2. Get table statistics
python scripts/manage_database.py --stats

# 3. Query specific tables
python scripts/manage_database.py --query "SELECT COUNT(*) FROM documents"

# 4. List all indexes
python scripts/manage_database.py --indexes

# 5. If issues found, reset database
python scripts/manage_database.py --reset
```

---

## Quick Reference Table

| Operation           | Command                                                       |
| ------------------- | ------------------------------------------------------------- |
| Create all tables   | `python scripts/manage_database.py --create-all`              |
| Drop all tables     | `python scripts/manage_database.py --drop-all`                |
| Drop specific table | `python scripts/manage_database.py --drop-table <table_name>` |
| Reset database      | `python scripts/manage_database.py --reset`                   |
| Show info           | `python scripts/manage_database.py --info`                    |
| Show stats          | `python scripts/manage_database.py --stats`                   |
| Clear all data      | `python scripts/manage_database.py --clear-data`              |
| Backup database     | `python scripts/manage_database.py --backup`                  |
| List indexes        | `python scripts/manage_database.py --indexes`                 |
| Run query           | `python scripts/manage_database.py --query "<SQL>"`           |
| Show help           | `python scripts/manage_database.py --help`                    |

---

## Common Queries

### User Management

```bash
# Count all users
python scripts/manage_database.py --query "SELECT COUNT(*) as total_users FROM users"

# Get all active users
python scripts/manage_database.py --query "SELECT id, username, email, role FROM users WHERE is_active = 1"

# Get admin users
python scripts/manage_database.py --query "SELECT id, username, email FROM users WHERE role = 'admin'"

# Get users by creation date
python scripts/manage_database.py --query "SELECT id, username, created_at FROM users ORDER BY created_at DESC"
```

### Document Management

```bash
# Count all documents
python scripts/manage_database.py --query "SELECT COUNT(*) as total_documents FROM documents"

# Get documents by category
python scripts/manage_database.py --query "SELECT COUNT(*) as count, document_category FROM documents GROUP BY document_category"

# Get user's documents
python scripts/manage_database.py --query "SELECT * FROM documents WHERE owner_id = 1"

# Get active documents
python scripts/manage_database.py --query "SELECT COUNT(*) as active_docs FROM documents WHERE status = 'active'"

# Get profile images
python scripts/manage_database.py --query "SELECT * FROM documents WHERE document_category = 'profile_image'"
```

### Item & Assignment Management

```bash
# Count all items
python scripts/manage_database.py --query "SELECT COUNT(*) as total_items FROM items"

# Get items by category
python scripts/manage_database.py --query "SELECT category, COUNT(*) as count FROM items GROUP BY category"

# Count active assignments
python scripts/manage_database.py --query "SELECT COUNT(*) as active_assignments FROM item_assignments WHERE status = 'assigned'"

# Get assignment history for an item
python scripts/manage_database.py --query "SELECT * FROM item_assignments WHERE item_id = 1"

# Get items in poor condition
python scripts/manage_database.py --query "SELECT * FROM items WHERE condition = 'poor'"
```

### Session Management

```bash
# Count all refresh token sessions
python scripts/manage_database.py --query "SELECT COUNT(*) as total_sessions FROM refresh_token_sessions"

# Get active sessions
python scripts/manage_database.py --query "SELECT COUNT(*) as active_sessions FROM refresh_token_sessions WHERE is_active = 1"

# Get revoked sessions
python scripts/manage_database.py --query "SELECT COUNT(*) as revoked FROM refresh_token_sessions WHERE revoked_at IS NOT NULL"

# Get sessions for a user
python scripts/manage_database.py --query "SELECT * FROM refresh_token_sessions WHERE user_id = 1"
```

---

## Error Handling

If you encounter errors:

### "Table already exists" Error

```bash
# Solution: Drop the table first, then create
python scripts/manage_database.py --drop-table <table_name>
python scripts/manage_database.py --create-all
```

### "Database is locked" Error (SQLite)

```bash
# Solution: Close all connections and try again
# Or reset the database
python scripts/manage_database.py --reset
```

### "Foreign key constraint failed" Error

```bash
# Solution: Clear data in dependency order
python scripts/manage_database.py --clear-data
```

### Connection Issues

```bash
# Verify database file exists
ls -la app.db

# Check database info
python scripts/manage_database.py --info

# If database is corrupted, backup and reset
python scripts/manage_database.py --backup
python scripts/manage_database.py --reset
```

---

## Tips & Best Practices

1. **Always Backup Before Major Operations**

   ```bash
   python scripts/manage_database.py --backup
   ```

2. **Check Database State Regularly**

   ```bash
   python scripts/manage_database.py --stats
   ```

3. **Use Confirmation Prompts**
   - Script requires confirmation for destructive operations
   - Type "yes" to proceed, anything else to cancel

4. **Export Backup Files**

   ```bash
   # Backup files are in backup/ directory
   cd backup
   ls -la
   ```

5. **Schedule Regular Backups**
   ```bash
   # Add to cron job (Linux/Mac)
   0 2 * * * cd /path/to/project && python scripts/manage_database.py --backup
   ```

---

## Integration with Other Commands

### Run with Application Startup

```bash
# Create database, then run app
python scripts/manage_database.py --create-all && python -m uvicorn app.main:app --reload
```

### Development Workflow

```bash
# Setup development database
python scripts/manage_database.py --reset

# Run tests
pytest

# Check data after tests
python scripts/manage_database.py --stats
```

### Deployment Workflow

```bash
# 1. Backup production database
python scripts/manage_database.py --backup

# 2. Verify current state
python scripts/manage_database.py --info

# 3. Apply migrations if needed
python scripts/manage_database.py --create-all

# 4. Confirm migration success
python scripts/manage_database.py --stats
```

---

## Help & Documentation

```bash
# Show all available commands
python scripts/manage_database.py --help

# Show script usage
python scripts/manage_database.py

# View script source code
cat scripts/manage_database.py
```

---

## Related Documentation

- [DATABASE_SCHEMA.md](../DATABASE_SCHEMA.md) - Detailed schema documentation
- [app/models/](../app/models/) - SQLAlchemy model definitions
- [app/db/database.py](../app/db/database.py) - Database configuration
