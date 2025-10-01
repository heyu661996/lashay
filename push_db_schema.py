#!/usr/bin/env python3
"""
Database Schema Push Script
Pushes all migrations to a Supabase database
"""

import os
import sys
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv('VITE_SUPABASE_URL')
SUPABASE_KEY = os.getenv('VITE_SUPABASE_ANON_KEY')

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Error: VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY must be set in .env")
    sys.exit(1)

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def read_migration_file(filepath):
    """Read SQL migration file"""
    with open(filepath, 'r') as f:
        return f.read()

def push_schema():
    """Push all migrations to database"""
    print("=" * 60)
    print("DATABASE SCHEMA PUSH")
    print("=" * 60)
    print(f"\nTarget Database: {SUPABASE_URL}")
    print("\nReading migration files...\n")

    migrations_dir = 'supabase/migrations'

    if not os.path.exists(migrations_dir):
        print(f"Error: {migrations_dir} directory not found")
        sys.exit(1)

    migration_files = sorted([f for f in os.listdir(migrations_dir) if f.endswith('.sql')])

    if not migration_files:
        print("No migration files found")
        sys.exit(1)

    print(f"Found {len(migration_files)} migration file(s):\n")
    for mf in migration_files:
        print(f"  - {mf}")

    print("\n" + "=" * 60)
    confirm = input("\nProceed with schema push? (yes/no): ")

    if confirm.lower() != 'yes':
        print("Aborted.")
        sys.exit(0)

    print("\nPushing migrations...\n")

    for migration_file in migration_files:
        filepath = os.path.join(migrations_dir, migration_file)
        print(f"Executing: {migration_file}...")

        try:
            sql_content = read_migration_file(filepath)

            # Execute SQL via Supabase RPC or direct query
            # Note: This is a simplified version. For production, use proper migration tools
            result = supabase.rpc('exec_sql', {'query': sql_content}).execute()

            print(f"  ✓ Success")
        except Exception as e:
            # If RPC doesn't exist, try direct execution
            try:
                result = supabase.postgrest.rpc('exec_sql', {'query': sql_content}).execute()
                print(f"  ✓ Success")
            except Exception as e2:
                print(f"  ✗ Error: {str(e2)}")
                print(f"  Note: Manual execution may be required via Supabase SQL Editor")

    print("\n" + "=" * 60)
    print("Schema push complete!")
    print("=" * 60)
    print("\nTo verify tables were created:")
    print("  1. Go to Supabase Dashboard")
    print("  2. Navigate to Table Editor")
    print("  3. Check for tables: invoices, payments, channels, etc.")
    print("\n")

if __name__ == '__main__':
    push_schema()
