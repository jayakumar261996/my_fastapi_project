# Database Management - Quick Start

Run terminal commands from the project root to manage your database.

## Most Common Commands

```bash
# 1. Create all database tables
python scripts/manage_database.py --create-all

# 2. View database info
python scripts/manage_database.py --info

# 3. Show table statistics
python scripts/manage_database.py --stats

# 4. Backup database
python scripts/manage_database.py --backup

# 5. Reset database (DELETE ALL DATA - be careful!)
python scripts/manage_database.py --reset

# 6. Clear all data but keep table structure
python scripts/manage_database.py --clear-data

# 7. List all database indexes
python scripts/manage_database.py --indexes

# 8. Run custom SQL query
python scripts/manage_database.py --query "SELECT * FROM users"
```

## Available Options

| Command               | Description                                 |
| --------------------- | ------------------------------------------- |
| `--create-all`        | Create all database tables                  |
| `--drop-all`          | Drop all tables (⚠️ Deletes ALL data)       |
| `--drop-table <name>` | Drop a specific table                       |
| `--reset`             | Reset entire database (⚠️ Deletes ALL data) |
| `--info`              | Show database structure and columns         |
| `--stats`             | Show record count for each table            |
| `--backup`            | Create SQL backup file                      |
| `--clear-data`        | Delete all data (keeps table structure)     |
| `--indexes`           | List all database indexes                   |
| `--query "<SQL>"`     | Execute custom SQL query                    |

## Examples

### Check Database Status

```bash
python scripts/manage_database.py --stats
```

### Query Specific Table

```bash
python scripts/manage_database.py --query "SELECT COUNT(*) FROM documents"
```

### Get Users by Role

```bash
python scripts/manage_database.py --query "SELECT * FROM users WHERE role = 'admin'"
```

### Backup Before Changes

```bash
python scripts/manage_database.py --backup
```

### Drop Specific Table

```bash
python scripts/manage_database.py --drop-table documents
```

## Full Documentation

See [MANAGE_DATABASE_COMMANDS.md](../MANAGE_DATABASE_COMMANDS.md) for complete documentation with:

- Detailed command explanations
- Common query examples
- Error troubleshooting
- Best practices
- Integration workflows

## Database Schema

See [DATABASE_SCHEMA.md](../DATABASE_SCHEMA.md) for:

- Complete table definitions
- Column descriptions
- Relationships between tables
- Data types reference
- SQL creation scripts
