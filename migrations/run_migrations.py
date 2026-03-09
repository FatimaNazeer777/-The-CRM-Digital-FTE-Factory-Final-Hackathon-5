#!/usr/bin/env python3
"""
FlowSync Database Migration Runner
Applies SQL migrations to the database
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get database URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://fte_user:changeme@localhost:5432/fte_db"
)

MIGRATIONS_DIR = Path(__file__).parent


def run_migration(migration_file: str):
    """Run a single migration file"""
    import psycopg2
    from psycopg2.errors import DuplicateFile

    migration_path = MIGRATIONS_DIR / migration_file

    if not migration_path.exists():
        print(f"[ERROR] Migration file not found: {migration_file}")
        return False

    print(f"[INFO] Running migration: {migration_file}")

    try:
        # Connect to database
        conn = psycopg2.connect(DATABASE_URL)
        conn.autocommit = False
        cursor = conn.cursor()

        # Read and execute migration
        with open(migration_path, 'r') as f:
            sql = f.read()

        cursor.execute(sql)
        conn.commit()

        print(f"[OK] Migration completed: {migration_file}")
        return True

    except Exception as e:
        print(f"[ERROR] Migration failed: {e}")
        if 'conn' in locals():
            conn.rollback()
        return False

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()


def run_all_migrations():
    """Run all pending migrations"""
    import psycopg2

    # Get list of migration files
    migration_files = sorted([
        f for f in os.listdir(MIGRATIONS_DIR)
        if f.endswith('.sql') and f.startswith('00')
    ])

    if not migration_files:
        print("[WARN] No migration files found")
        return

    print(f"[INFO] Found {len(migration_files)} migration(s)")

    # Run each migration
    for migration in migration_files:
        run_migration(migration)

    print("[OK] All migrations completed")


def init_database():
    """Initialize database using SQLAlchemy models"""
    sys.path.insert(0, str(Path(__file__).parent.parent))

    from src.db.connection import init_db

    print("[INFO] Initializing database with SQLAlchemy...")
    init_db()
    print("[OK] Database initialized")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Database Migration Runner")
    parser.add_argument(
        "--method",
        choices=["sql", "sqlalchemy"],
        default="sqlalchemy",
        help="Migration method: sql (raw SQL) or sqlalchemy (ORM)"
    )
    parser.add_argument(
        "--file",
        help="Specific migration file to run (optional)"
    )

    args = parser.parse_args()

    if args.file:
        run_migration(args.file)
    elif args.method == "sql":
        run_all_migrations()
    else:
        init_database()
