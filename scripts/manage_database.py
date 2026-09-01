#!/usr/bin/env python3
"""
Database Management Script

Comprehensive database management utility for FastAPI Document Management System.
Supports creating tables, deleting tables, resetting database, and more.

Usage:
    python manage_database.py --help
    python manage_database.py --create-all
    python manage_database.py --drop-all
    python manage_database.py --reset
    python manage_database.py --info
    python manage_database.py --backup
    python manage_database.py --clear-data
"""

from sqlalchemy import text, inspect
from app.db.database import engine, Base, SessionLocal
from app.models import User, Item, ItemAssignment, Document, RefreshTokenSession
import argparse
import sys
import os
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports BEFORE importing app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_success(message):
    """Print success message in green"""
    print(f"✓ {message}")


def print_error(message):
    """Print error message in red"""
    print(f"✗ {message}")


def print_info(message):
    """Print info message in blue"""
    print(f"ℹ {message}")


def create_all_tables():
    """Create all tables"""
    print_header("Creating All Tables")
    try:
        Base.metadata.create_all(bind=engine)
        print_success("All tables created successfully!")
        return True
    except Exception as e:
        print_error(f"Failed to create tables: {str(e)}")
        return False


def drop_all_tables():
    """Drop all tables"""
    print_header("Dropping All Tables")
    try:
        response = input(
            "⚠️  WARNING: This will delete ALL data! Continue? (yes/no): ").strip().lower()
        if response != 'yes':
            print_info("Operation cancelled")
            return False

        Base.metadata.drop_all(bind=engine)
        print_success("All tables dropped successfully!")
        return True
    except Exception as e:
        print_error(f"Failed to drop tables: {str(e)}")
        return False


def drop_single_table(table_name):
    """Drop a single table"""
    print_header(f"Dropping Table: {table_name}")
    try:
        response = input(
            f"⚠️  WARNING: This will delete all data in {table_name}! Continue? (yes/no): ").strip().lower()
        if response != 'yes':
            print_info("Operation cancelled")
            return False

        with engine.connect() as connection:
            connection.execute(text(f"DROP TABLE IF EXISTS {table_name}"))
            connection.commit()
        print_success(f"Table '{table_name}' dropped successfully!")
        return True
    except Exception as e:
        print_error(f"Failed to drop table: {str(e)}")
        return False


def reset_database():
    """Reset database - drop all and recreate"""
    print_header("Resetting Database")
    try:
        response = input(
            "⚠️  WARNING: This will DELETE ALL DATA and recreate tables! Continue? (yes/no): ").strip().lower()
        if response != 'yes':
            print_info("Operation cancelled")
            return False

        print_info("Dropping all tables...")
        Base.metadata.drop_all(bind=engine)
        print_success("All tables dropped")

        print_info("Recreating all tables...")
        Base.metadata.create_all(bind=engine)
        print_success("All tables recreated successfully!")
        return True
    except Exception as e:
        print_error(f"Failed to reset database: {str(e)}")
        return False


def display_database_info():
    """Display database information"""
    print_header("Database Information")

    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        print(f"\nDatabase Engine: {engine.url}")
        print(f"Total Tables: {len(tables)}\n")

        if not tables:
            print_info("No tables found in database")
            return True

        print("Tables:")
        for table_name in sorted(tables):
            columns = inspector.get_columns(table_name)
            print(f"\n  {table_name}:")
            print(f"    Columns: {len(columns)}")
            for column in columns:
                nullable = "NULL" if column['nullable'] else "NOT NULL"
                print(
                    f"      - {column['name']}: {column['type']} ({nullable})")

        # Count records
        print("\n" + "-" * 70)
        print("Record Count:")
        session = SessionLocal()
        try:
            for table_name in sorted(tables):
                try:
                    count = session.query(
                        Base.metadata.tables[table_name]).count()
                    print(f"  {table_name}: {count} records")
                except:
                    pass
        finally:
            session.close()

        return True
    except Exception as e:
        print_error(f"Failed to retrieve database info: {str(e)}")
        return False


def clear_all_data():
    """Clear all data from tables (keep table structure)"""
    print_header("Clearing All Data")

    try:
        response = input(
            "⚠️  WARNING: This will DELETE ALL DATA from all tables! Continue? (yes/no): ").strip().lower()
        if response != 'yes':
            print_info("Operation cancelled")
            return False

        tables_to_clear = [
            'refresh_token_sessions',
            'documents',
            'item_assignments',
            'items',
            'users'
        ]

        with engine.connect() as connection:
            # Disable foreign key checks for SQLite
            try:
                connection.execute(text("PRAGMA foreign_keys = OFF"))
            except:
                pass

            for table_name in tables_to_clear:
                try:
                    connection.execute(text(f"DELETE FROM {table_name}"))
                    print_success(f"Cleared table: {table_name}")
                except Exception as e:
                    print_info(f"Skipped table {table_name}: {str(e)}")

            # Reset auto-increment for SQLite
            try:
                connection.execute(text("DELETE FROM sqlite_sequence"))
                print_success("Reset auto-increment counters")
            except:
                pass

            # Re-enable foreign key checks
            try:
                connection.execute(text("PRAGMA foreign_keys = ON"))
            except:
                pass

            connection.commit()

        print_success("All data cleared successfully!")
        return True
    except Exception as e:
        print_error(f"Failed to clear data: {str(e)}")
        return False


def backup_database():
    """Backup database to SQL file"""
    print_header("Backing Up Database")

    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"backup/database_backup_{timestamp}.sql"

        # Create backup directory if not exists
        Path("backup").mkdir(exist_ok=True)

        # Export database
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        if not tables:
            print_error("No tables found to backup")
            return False

        with open(backup_file, 'w') as f:
            # Write header
            f.write(f"-- Database Backup\n")
            f.write(f"-- Created: {datetime.now().isoformat()}\n")
            f.write(f"-- Tables: {', '.join(sorted(tables))}\n\n")

            # Get table creation SQL
            with engine.connect() as connection:
                for table_name in sorted(tables):
                    try:
                        result = connection.execute(
                            text(
                                f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
                        )
                        row = result.fetchone()
                        if row:
                            f.write(f"{row[0]};\n\n")
                    except:
                        pass

        file_size = os.path.getsize(backup_file) / 1024  # KB
        print_success(
            f"Database backed up to: {backup_file} ({file_size:.2f} KB)")
        return True
    except Exception as e:
        print_error(f"Failed to backup database: {str(e)}")
        return False


def list_all_indexes():
    """List all indexes in the database"""
    print_header("Database Indexes")

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text(
                    "SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' ORDER BY tbl_name")
            )
            indexes = result.fetchall()

            if not indexes:
                print_info("No indexes found")
                return True

            current_table = None
            for name, tbl_name, sql in indexes:
                if tbl_name != current_table:
                    print(f"\n{tbl_name}:")
                    current_table = tbl_name
                print(f"  - {name}")
                if sql:
                    print(f"    {sql}")

        return True
    except Exception as e:
        print_error(f"Failed to list indexes: {str(e)}")
        return False


def get_table_stats():
    """Get statistics for all tables"""
    print_header("Table Statistics")

    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        if not tables:
            print_info("No tables found")
            return True

        session = SessionLocal()
        try:
            total_records = 0
            for table_name in sorted(tables):
                try:
                    count = session.query(
                        Base.metadata.tables[table_name]).count()
                    total_records += count
                    status = "✓" if count > 0 else "○"
                    print(f"{status} {table_name:30} {count:6} records")
                except:
                    print(f"○ {table_name:30} {'N/A':>6}")

            print("-" * 50)
            print(f"{'TOTAL':30} {total_records:6} records")
        finally:
            session.close()

        return True
    except Exception as e:
        print_error(f"Failed to get table stats: {str(e)}")
        return False


def run_custom_query(query):
    """Run a custom SQL query"""
    print_header("Custom Query")

    try:
        with engine.connect() as connection:
            result = connection.execute(text(query))
            rows = result.fetchall()

            if rows:
                # Print header
                if result.keys():
                    print(f"\n{' | '.join(result.keys())}")
                    print("-" * 70)

                # Print rows
                for row in rows:
                    print(f"{' | '.join(str(val) for val in row)}")

                print(f"\nTotal rows: {len(rows)}")
            else:
                print_info("Query returned no results")

        return True
    except Exception as e:
        print_error(f"Failed to execute query: {str(e)}")
        return False


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Database Management Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python manage_database.py --create-all      Create all tables
  python manage_database.py --drop-all        Drop all tables
  python manage_database.py --reset           Reset database (drop + create)
  python manage_database.py --info            Show database information
  python manage_database.py --stats           Show table statistics
  python manage_database.py --backup          Backup database
  python manage_database.py --clear-data      Clear all data (keep structure)
  python manage_database.py --indexes         List all indexes
  python manage_database.py --query "SELECT * FROM users"  Run custom query
        """
    )

    parser.add_argument('--create-all', action='store_true',
                        help='Create all tables')
    parser.add_argument('--drop-all', action='store_true',
                        help='Drop all tables')
    parser.add_argument('--drop-table', type=str, help='Drop specific table')
    parser.add_argument('--reset', action='store_true',
                        help='Reset database (drop all + create all)')
    parser.add_argument('--info', action='store_true',
                        help='Display database information')
    parser.add_argument('--stats', action='store_true',
                        help='Display table statistics')
    parser.add_argument('--backup', action='store_true',
                        help='Backup database')
    parser.add_argument('--clear-data', action='store_true',
                        help='Clear all data from tables')
    parser.add_argument('--indexes', action='store_true',
                        help='List all indexes')
    parser.add_argument('--query', type=str, help='Run custom SQL query')

    args = parser.parse_args()

    # If no arguments provided, show help
    if not any(vars(args).values()):
        parser.print_help()
        return

    # Execute commands
    if args.create_all:
        create_all_tables()

    if args.drop_all:
        drop_all_tables()

    if args.drop_table:
        drop_single_table(args.drop_table)

    if args.reset:
        reset_database()

    if args.info:
        display_database_info()

    if args.stats:
        get_table_stats()

    if args.backup:
        backup_database()

    if args.clear_data:
        clear_all_data()

    if args.indexes:
        list_all_indexes()

    if args.query:
        run_custom_query(args.query)


if __name__ == '__main__':
    main()
