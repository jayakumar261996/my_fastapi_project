# Database Schema Documentation

Complete SQL schema and table management guide for FastAPI Document Management System.

---

## Table of Contents

1. [Database Overview](#database-overview)
2. [Table Schemas](#table-schemas)
3. [Creating Tables](#creating-tables)
4. [Deleting Tables](#deleting-tables)
5. [Database Utilities](#database-utilities)
6. [Data Types Reference](#data-types-reference)

---

## Database Overview

**Database Type:** SQLite (Development) | PostgreSQL (Production)  
**ORM:** SQLAlchemy 2.0+  
**Total Tables:** 6

### Table Relationships

```
users (1) ──────────┬──────── (N) items
                    ├──────── (N) item_assignments
                    ├──────── (N) documents
                    └──────── (N) refresh_token_sessions

items (1) ──────────┬──────── (N) item_assignments
                    └──────── (N) documents

item_assignments (1) ────────────── (N) documents
```

---

## Table Schemas

### 1. `users` Table

**Purpose:** User account management and authentication

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT 1,
    profile_image_url TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
```

**Columns:**

- `id`: Unique user identifier (Primary Key)
- `username`: Unique username (max 50 chars)
- `email`: Unique email address (max 100 chars)
- `hashed_password`: Bcrypt hashed password (max 255 chars)
- `role`: User role - 'user' or 'admin' (max 20 chars)
- `is_active`: Account status flag (TRUE/FALSE)
- `profile_image_url`: URL to Cloudinary profile image
- `created_at`: Account creation timestamp
- `updated_at`: Last update timestamp

**Constraints:**

- Primary Key: `id`
- Unique: `username`, `email`, `profile_image_url`
- Not Null: `username`, `email`, `hashed_password`, `role`, `is_active`

---

### 2. `items` Table

**Purpose:** Inventory item tracking and management

```sql
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) UNIQUE NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    asset_tag VARCHAR(100) UNIQUE NOT NULL,
    purchase_date DATE,
    purchase_cost NUMERIC(10, 2),
    condition VARCHAR(20) NOT NULL DEFAULT 'good',
    created_by_user_id INTEGER NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

-- Indexes
CREATE INDEX idx_items_name ON items(name);
CREATE INDEX idx_items_asset_tag ON items(asset_tag);
CREATE INDEX idx_items_created_by_user_id ON items(created_by_user_id);
```

**Columns:**

- `id`: Unique item identifier (Primary Key)
- `name`: Item name, must be unique (max 255 chars)
- `category`: Item category (max 50 chars)
- `description`: Detailed item description
- `asset_tag`: Unique asset tracking tag (max 100 chars)
- `purchase_date`: Item purchase date
- `purchase_cost`: Item cost (decimal with 2 decimal places)
- `condition`: Item condition (e.g., 'good', 'fair', 'poor') (max 20 chars)
- `created_by_user_id`: User ID who created the item (Foreign Key)
- `created_at`: Item creation timestamp
- `updated_at`: Last update timestamp

**Constraints:**

- Primary Key: `id`
- Unique: `name`, `asset_tag`
- Foreign Key: `created_by_user_id` → `users.id`
- Not Null: `name`, `category`, `asset_tag`, `condition`, `created_by_user_id`

---

### 3. `item_assignments` Table

**Purpose:** Track item assignments to users

```sql
CREATE TABLE item_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    assigned_to_user_id INTEGER NOT NULL,
    assigned_by_user_id INTEGER NOT NULL,
    assignment_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    return_date DATETIME,
    status VARCHAR(20) NOT NULL DEFAULT 'assigned',
    notes TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_to_user_id) REFERENCES users(id),
    FOREIGN KEY (assigned_by_user_id) REFERENCES users(id),
    UNIQUE(item_id, assignment_date)
);

-- Indexes
CREATE INDEX idx_item_assignments_item_id ON item_assignments(item_id);
CREATE INDEX idx_item_assignments_assigned_to_user_id ON item_assignments(assigned_to_user_id);
CREATE INDEX idx_item_assignments_assigned_by_user_id ON item_assignments(assigned_by_user_id);
CREATE INDEX idx_item_assignments_status ON item_assignments(status);
```

**Columns:**

- `id`: Unique assignment identifier (Primary Key)
- `item_id`: Referenced item (Foreign Key, CASCADE delete)
- `assigned_to_user_id`: User receiving the item (Foreign Key)
- `assigned_by_user_id`: User assigning the item (Foreign Key)
- `assignment_date`: When item was assigned
- `return_date`: When item was returned (NULL if still assigned)
- `status`: Assignment status - 'assigned', 'returned', 'lost' (max 20 chars)
- `notes`: Additional assignment notes
- `created_at`: Record creation timestamp
- `updated_at`: Last update timestamp

**Constraints:**

- Primary Key: `id`
- Foreign Keys: `item_id` → `items.id` (ON DELETE CASCADE), `assigned_to_user_id` → `users.id`, `assigned_by_user_id` → `users.id`
- Unique: `(item_id, assignment_date)` - Prevents duplicate simultaneous assignments
- Not Null: `item_id`, `assigned_to_user_id`, `assigned_by_user_id`, `status`

---

### 4. `documents` Table

**Purpose:** Store document metadata and Cloudinary file references

```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name VARCHAR(255) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_size BIGINT NOT NULL,
    cloudinary_url TEXT NOT NULL,
    cloudinary_public_id VARCHAR(255) UNIQUE NOT NULL,
    document_category VARCHAR(50) NOT NULL,
    description TEXT,
    owner_id INTEGER NOT NULL,
    created_by_user_id INTEGER NOT NULL,
    related_item_id INTEGER,
    related_assignment_id INTEGER,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (related_item_id) REFERENCES items(id) ON DELETE CASCADE,
    FOREIGN KEY (related_assignment_id) REFERENCES item_assignments(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_documents_file_name ON documents(file_name);
CREATE INDEX idx_documents_cloudinary_public_id ON documents(cloudinary_public_id);
CREATE INDEX idx_documents_document_category ON documents(document_category);
CREATE INDEX idx_documents_owner_id ON documents(owner_id);
CREATE INDEX idx_documents_created_by_user_id ON documents(created_by_user_id);
CREATE INDEX idx_documents_related_item_id ON documents(related_item_id);
CREATE INDEX idx_documents_related_assignment_id ON documents(related_assignment_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created_at ON documents(created_at);
```

**Columns:**

- `id`: Unique document identifier (Primary Key)
- `file_name`: Original file name (max 255 chars)
- `file_type`: File MIME type (max 50 chars)
- `file_size`: File size in bytes (BigInteger)
- `cloudinary_url`: Full Cloudinary URL to file
- `cloudinary_public_id`: Cloudinary unique identifier (max 255 chars)
- `document_category`: Document category (max 50 chars)
  - Allowed: `profile_image`, `policy_document`, `maintenance_record`, `warranty`, `receipt`, `other`
- `description`: Document description/notes
- `owner_id`: Document owner user ID (Foreign Key, CASCADE delete)
- `created_by_user_id`: User who uploaded document (Foreign Key, CASCADE delete)
- `related_item_id`: Associated item if any (Foreign Key, CASCADE delete, optional)
- `related_assignment_id`: Associated assignment if any (Foreign Key, CASCADE delete, optional)
- `status`: Document status - 'active', 'archived', 'deleted' (max 20 chars)
- `created_at`: Upload timestamp
- `updated_at`: Last update timestamp

**Constraints:**

- Primary Key: `id`
- Unique: `cloudinary_public_id`
- Foreign Keys: `owner_id` → `users.id` (CASCADE), `created_by_user_id` → `users.id` (CASCADE), `related_item_id` → `items.id` (CASCADE), `related_assignment_id` → `item_assignments.id` (CASCADE)
- Not Null: `file_name`, `file_type`, `file_size`, `cloudinary_url`, `cloudinary_public_id`, `document_category`, `owner_id`, `created_by_user_id`, `status`

---

### 5. `refresh_token_sessions` Table

**Purpose:** Manage JWT refresh token sessions for secure authentication

```sql
CREATE TABLE refresh_token_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    jti VARCHAR(64) UNIQUE NOT NULL,
    family_id VARCHAR(64) NOT NULL,
    token_hash VARCHAR(128) UNIQUE NOT NULL,
    issued_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NOT NULL,
    revoked_at DATETIME,
    revoked_reason VARCHAR(255),
    replaced_by_session_id INTEGER,
    last_used_at DATETIME,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (replaced_by_session_id) REFERENCES refresh_token_sessions(id) ON DELETE SET NULL
);

-- Indexes
CREATE INDEX idx_refresh_token_sessions_user_id ON refresh_token_sessions(user_id);
CREATE INDEX idx_refresh_token_sessions_jti ON refresh_token_sessions(jti);
CREATE INDEX idx_refresh_token_sessions_family_id ON refresh_token_sessions(family_id);
CREATE INDEX idx_refresh_token_sessions_token_hash ON refresh_token_sessions(token_hash);
```

**Columns:**

- `id`: Unique session identifier (Primary Key)
- `user_id`: Associated user (Foreign Key, CASCADE delete)
- `jti`: JWT ID unique identifier (max 64 chars)
- `family_id`: Token family identifier for rotation tracking (max 64 chars)
- `token_hash`: SHA256 hash of refresh token (max 128 chars)
- `issued_at`: Token issue timestamp
- `expires_at`: Token expiration timestamp
- `revoked_at`: Revocation timestamp (NULL if active)
- `revoked_reason`: Reason for revocation (max 255 chars)
- `replaced_by_session_id`: ID of replacement session if rotated
- `last_used_at`: Last usage timestamp
- `is_active`: Session active status (TRUE/FALSE)
- `created_at`: Session creation timestamp
- `updated_at`: Last update timestamp

**Constraints:**

- Primary Key: `id`
- Unique: `jti`, `token_hash`
- Foreign Keys: `user_id` → `users.id` (CASCADE), `replaced_by_session_id` → `refresh_token_sessions.id` (SET NULL)
- Not Null: `user_id`, `jti`, `family_id`, `token_hash`, `issued_at`, `expires_at`, `is_active`

---

## Creating Tables

### Option 1: Auto-Create with SQLAlchemy (Recommended)

Run this Python script to create all tables automatically:

```python
from app.db.database import engine, Base

# Create all tables
Base.metadata.create_all(bind=engine)
print("✓ All tables created successfully!")
```

Or use the bootstrap script:

```bash
python scripts/db_bootstrap_check.py
```

### Option 2: Manual SQL Creation

Create all tables using raw SQL:

```sql
-- Create users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT 1,
    profile_image_url TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create items table
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) UNIQUE NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    asset_tag VARCHAR(100) UNIQUE NOT NULL,
    purchase_date DATE,
    purchase_cost NUMERIC(10, 2),
    condition VARCHAR(20) NOT NULL DEFAULT 'good',
    created_by_user_id INTEGER NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

-- Create item_assignments table
CREATE TABLE item_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    assigned_to_user_id INTEGER NOT NULL,
    assigned_by_user_id INTEGER NOT NULL,
    assignment_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    return_date DATETIME,
    status VARCHAR(20) NOT NULL DEFAULT 'assigned',
    notes TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_to_user_id) REFERENCES users(id),
    FOREIGN KEY (assigned_by_user_id) REFERENCES users(id),
    UNIQUE(item_id, assignment_date)
);

-- Create documents table
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name VARCHAR(255) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_size BIGINT NOT NULL,
    cloudinary_url TEXT NOT NULL,
    cloudinary_public_id VARCHAR(255) UNIQUE NOT NULL,
    document_category VARCHAR(50) NOT NULL,
    description TEXT,
    owner_id INTEGER NOT NULL,
    created_by_user_id INTEGER NOT NULL,
    related_item_id INTEGER,
    related_assignment_id INTEGER,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (related_item_id) REFERENCES items(id) ON DELETE CASCADE,
    FOREIGN KEY (related_assignment_id) REFERENCES item_assignments(id) ON DELETE CASCADE
);

-- Create refresh_token_sessions table
CREATE TABLE refresh_token_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    jti VARCHAR(64) UNIQUE NOT NULL,
    family_id VARCHAR(64) NOT NULL,
    token_hash VARCHAR(128) UNIQUE NOT NULL,
    issued_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NOT NULL,
    revoked_at DATETIME,
    revoked_reason VARCHAR(255),
    replaced_by_session_id INTEGER,
    last_used_at DATETIME,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (replaced_by_session_id) REFERENCES refresh_token_sessions(id) ON DELETE SET NULL
);

-- Create all indexes
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

CREATE INDEX idx_items_name ON items(name);
CREATE INDEX idx_items_asset_tag ON items(asset_tag);
CREATE INDEX idx_items_created_by_user_id ON items(created_by_user_id);

CREATE INDEX idx_item_assignments_item_id ON item_assignments(item_id);
CREATE INDEX idx_item_assignments_assigned_to_user_id ON item_assignments(assigned_to_user_id);
CREATE INDEX idx_item_assignments_assigned_by_user_id ON item_assignments(assigned_by_user_id);
CREATE INDEX idx_item_assignments_status ON item_assignments(status);

CREATE INDEX idx_documents_file_name ON documents(file_name);
CREATE INDEX idx_documents_cloudinary_public_id ON documents(cloudinary_public_id);
CREATE INDEX idx_documents_document_category ON documents(document_category);
CREATE INDEX idx_documents_owner_id ON documents(owner_id);
CREATE INDEX idx_documents_created_by_user_id ON documents(created_by_user_id);
CREATE INDEX idx_documents_related_item_id ON documents(related_item_id);
CREATE INDEX idx_documents_related_assignment_id ON documents(related_assignment_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created_at ON documents(created_at);

CREATE INDEX idx_refresh_token_sessions_user_id ON refresh_token_sessions(user_id);
CREATE INDEX idx_refresh_token_sessions_jti ON refresh_token_sessions(jti);
CREATE INDEX idx_refresh_token_sessions_family_id ON refresh_token_sessions(family_id);
CREATE INDEX idx_refresh_token_sessions_token_hash ON refresh_token_sessions(token_hash);
```

---

## Deleting Tables

### ⚠️ WARNING: Deleting tables will permanently remove all data!

### Option 1: Delete Single Table

```sql
-- Drop users table (cascades to related tables)
DROP TABLE IF EXISTS users;

-- Drop items table
DROP TABLE IF EXISTS items;

-- Drop item_assignments table
DROP TABLE IF EXISTS item_assignments;

-- Drop documents table
DROP TABLE IF EXISTS documents;

-- Drop refresh_token_sessions table
DROP TABLE IF EXISTS refresh_token_sessions;
```

### Option 2: Delete All Tables (Complete Database Reset)

```sql
-- Drop all tables in cascade order
DROP TABLE IF EXISTS refresh_token_sessions;
DROP TABLE IF EXISTS documents;
DROP TABLE IF EXISTS item_assignments;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS users;
```

### Option 3: Delete All Tables Using SQLAlchemy

```python
from app.db.database import engine, Base

# Drop all tables
Base.metadata.drop_all(bind=engine)
print("✓ All tables dropped successfully!")
```

### Option 4: Reset Database (Drop All + Recreate)

```python
from app.db.database import engine, Base

# Drop all tables
Base.metadata.drop_all(bind=engine)
print("✓ All tables dropped")

# Recreate all tables
Base.metadata.create_all(bind=engine)
print("✓ All tables recreated successfully!")
```

Or use the reset script:

```bash
python scripts/reset_database.py
```

---

## Database Utilities

### View All Tables

**SQLite:**

```sql
SELECT name FROM sqlite_master
WHERE type='table'
ORDER BY name;
```

**PostgreSQL:**

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
```

### View Table Structure

**SQLite:**

```sql
PRAGMA table_info(users);
PRAGMA table_info(items);
PRAGMA table_info(item_assignments);
PRAGMA table_info(documents);
PRAGMA table_info(refresh_token_sessions);
```

**PostgreSQL:**

```sql
\d users
\d items
\d item_assignments
\d documents
\d refresh_token_sessions
```

### Count Records in All Tables

```sql
SELECT 'users' as table_name, COUNT(*) as record_count FROM users
UNION ALL
SELECT 'items', COUNT(*) FROM items
UNION ALL
SELECT 'item_assignments', COUNT(*) FROM item_assignments
UNION ALL
SELECT 'documents', COUNT(*) FROM documents
UNION ALL
SELECT 'refresh_token_sessions', COUNT(*) FROM refresh_token_sessions;
```

### View All Indexes

**SQLite:**

```sql
SELECT name, tbl_name, sql FROM sqlite_master
WHERE type='index'
ORDER BY tbl_name;
```

### Get Foreign Key Relationships

**SQLite:**

```sql
PRAGMA foreign_key_list(documents);
PRAGMA foreign_key_list(items);
PRAGMA foreign_key_list(item_assignments);
```

### Clear All Data (Keep Tables)

```sql
-- Delete all records from tables
DELETE FROM refresh_token_sessions;
DELETE FROM documents;
DELETE FROM item_assignments;
DELETE FROM items;
DELETE FROM users;

-- Reset auto-increment counters (SQLite)
DELETE FROM sqlite_sequence;
```

---

## Data Types Reference

### SQLAlchemy to SQL Type Mapping

| SQLAlchemy Type | SQLite     | PostgreSQL | Description             |
| --------------- | ---------- | ---------- | ----------------------- |
| `Integer`       | INTEGER    | INTEGER    | Whole numbers           |
| `String(n)`     | VARCHAR(n) | VARCHAR(n) | Text up to n characters |
| `Text`          | TEXT       | TEXT       | Long text (unlimited)   |
| `Boolean`       | BOOLEAN    | BOOLEAN    | TRUE/FALSE              |
| `DateTime`      | DATETIME   | TIMESTAMP  | Date and time           |
| `Date`          | DATE       | DATE       | Date only               |
| `Numeric(p, s)` | NUMERIC    | NUMERIC    | Decimal numbers         |
| `BigInteger`    | BIGINT     | BIGINT     | Large integers          |

### Common Constraints

| Constraint          | Usage                                               | Purpose                         |
| ------------------- | --------------------------------------------------- | ------------------------------- |
| `PRIMARY KEY`       | `id: Mapped[int] = mapped_column(primary_key=True)` | Uniquely identify records       |
| `UNIQUE`            | `unique=True`                                       | Ensure column values are unique |
| `NOT NULL`          | `nullable=False`                                    | Require value in column         |
| `FOREIGN KEY`       | `ForeignKey("table.column")`                        | Reference another table         |
| `DEFAULT`           | `default=value`                                     | Set default value               |
| `INDEX`             | `index=True`                                        | Improve query performance       |
| `ON DELETE CASCADE` | `ondelete="CASCADE"`                                | Auto-delete related records     |

---

## Backup and Restore

### Backup Database

**SQLite:**

```bash
# Create backup copy
cp app.db app.db.backup

# Or export to SQL
sqlite3 app.db .dump > backup.sql
```

**PostgreSQL:**

```bash
pg_dump -U username -d database_name > backup.sql
```

### Restore from Backup

**SQLite:**

```bash
# From copy
cp app.db.backup app.db

# From SQL dump
sqlite3 app.db < backup.sql
```

**PostgreSQL:**

```bash
psql -U username -d database_name < backup.sql
```

---

## Performance Optimization

### Add Indexes for Common Queries

```sql
-- Speed up user lookups by username/email
CREATE INDEX idx_users_username_email ON users(username, email);

-- Speed up document filtering by category and status
CREATE INDEX idx_documents_category_status ON documents(document_category, status);

-- Speed up assignment status queries
CREATE INDEX idx_assignments_status_date ON item_assignments(status, assignment_date);

-- Speed up item searches by category
CREATE INDEX idx_items_category ON items(category);
```

### Analyze Query Performance

**SQLite:**

```sql
EXPLAIN QUERY PLAN
SELECT * FROM documents
WHERE owner_id = 1 AND document_category = 'profile_image';
```

**PostgreSQL:**

```sql
EXPLAIN ANALYZE
SELECT * FROM documents
WHERE owner_id = 1 AND document_category = 'profile_image';
```

---

## Additional Resources

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- Project Models: `app/models/`
- Database Configuration: `app/db/database.py`
