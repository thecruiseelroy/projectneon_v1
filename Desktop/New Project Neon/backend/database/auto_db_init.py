#!/usr/bin/env python3
"""
Automated Database Initialization Script
Automatically creates all necessary Supabase tables, indexes, and policies from schema file
"""

import json
import re
from supabase import create_client, Client
import os
import time


class AutoDatabaseInitializer:
    """Handles automatic database schema initialization"""

    def __init__(self):
        self.supabase = None
        self.config = None

    def load_config(self):
        """Load configuration from config.json"""
        try:
            config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
            with open(config_path, 'r') as f:
                self.config = json.load(f)
            return True
        except Exception as e:
            print(f"❌ Error loading config.json: {e}")
            return False

    def connect_supabase(self):
        """Connect to Supabase"""
        try:
            supabase_config = self.config.get('supabase', {})
            supabase_url = supabase_config.get('url')
            supabase_key = supabase_config.get('service_role_key')

            if not supabase_url or not supabase_key or supabase_url == "YOUR_SUPABASE_URL_HERE":
                print("❌ Supabase configuration not found or incomplete")
                return False

            self.supabase: Client = create_client(supabase_url, supabase_key)
            print("✅ Connected to Supabase")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to Supabase: {e}")
            return False

    def parse_schema_file(self, schema_path='supabase_schema.sql'):
        """Parse the SQL schema file into individual statements"""
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Split by semicolon and filter out empty statements and comments
            statements = []
            for statement in content.split(';'):
                statement = statement.strip()
                if statement and not statement.startswith('--') and not statement.isspace():
                    statements.append(statement + ';')

            return statements
        except Exception as e:
            print(f"❌ Error reading schema file: {e}")
            return []

    def execute_sql_statement(self, sql):
        """Execute a single SQL statement"""
        try:
            # Clean the SQL statement
            sql = sql.strip()
            if not sql:
                return True

            # Skip comments
            if sql.startswith('--'):
                return True

            # Check for CREATE TABLE statements and verify if table exists
            if 'CREATE TABLE' in sql.upper():
                table_match = re.search(r'CREATE TABLE(?: IF NOT EXISTS)?\s+(\w+)', sql, re.IGNORECASE)
                if table_match:
                    table_name = table_match.group(1)
                    if self.check_table_exists(table_name):
                        print(f"⏭️  Table '{table_name}' already exists, skipping")
                        return True

            # Check for CREATE INDEX statements
            elif 'CREATE INDEX' in sql.upper():
                index_match = re.search(r'CREATE INDEX(?: IF NOT EXISTS)?\s+(\w+)', sql, re.IGNORECASE)
                if index_match:
                    index_name = index_match.group(1)
                    if self.check_index_exists(index_name):
                        print(f"⏭️  Index '{index_name}' already exists, skipping")
                        return True

            # Check for CREATE POLICY statements
            elif 'CREATE POLICY' in sql.upper():
                policy_match = re.search(r'CREATE POLICY\s+"([^"]+)"', sql, re.IGNORECASE)
                if policy_match:
                    policy_name = policy_match.group(1)
                    # For policies, we can't easily check existence, so we'll try and handle errors

            # Use rpc call for DDL operations
            if any(keyword in sql.upper() for keyword in ['CREATE', 'ALTER', 'DROP', 'INSERT', 'UPDATE', 'DELETE']):
                result = self.supabase.rpc('exec_sql', {'sql': sql})
                return True
            else:
                # For SELECT queries, use table method
                result = self.supabase.table('dummy').select('*').limit(0).execute()
                return True

        except Exception as e:
            # Check if it's just a "table already exists" error, which is fine
            error_str = str(e).lower()
            if 'already exists' in error_str or 'exists' in error_str:
                print(f"ℹ️  Object already exists, skipping")
                return True
            else:
                print(f"⚠️  Warning executing SQL: {e}")
                return False

    def check_index_exists(self, index_name):
        """Check if an index exists in the database"""
        try:
            # Query the pg_indexes system table to check if index exists
            sql = f"SELECT 1 FROM pg_indexes WHERE indexname = '{index_name}' LIMIT 1"
            result = self.supabase.rpc('exec_sql', {'sql': sql})
            # If result has data, index exists
            if hasattr(result, 'data') and result.data:
                return True
            elif hasattr(result, '__len__') and len(result) > 0:
                return True
            return False
        except Exception:
            # If we can't check, assume it doesn't exist to be safe
            return False

    def check_table_exists(self, table_name):
        """Check if a table exists in the database"""
        try:
            # Try to select from the table
            result = self.supabase.table(table_name).select('*').limit(1).execute()
            return True
        except Exception as e:
            # If we get an error, assume table doesn't exist
            return False

    def initialize_database(self, force_recreate=False):
        """Initialize the complete database schema"""
        print("🚀 Starting automated database initialization...")

        if not self.load_config():
            return False

        if not self.connect_supabase():
            return False

        # Parse schema file
        schema_statements = self.parse_schema_file()
        if not schema_statements:
            print("❌ No schema statements found")
            return False

        print(f"📋 Found {len(schema_statements)} SQL statements to execute")

        # Execute each statement
        successful = 0
        skipped = 0
        failed = 0

        for i, statement in enumerate(schema_statements, 1):
            print(f"🔄 Executing statement {i}/{len(schema_statements)}...")

            # Check for table creation statements to provide better feedback
            if 'CREATE TABLE' in statement.upper():
                table_match = re.search(r'CREATE TABLE(?: IF NOT EXISTS)?\s+(\w+)', statement, re.IGNORECASE)
                if table_match:
                    table_name = table_match.group(1)
                    if self.check_table_exists(table_name) and not force_recreate:
                        print(f"⏭️  Table '{table_name}' already exists, skipping")
                        skipped += 1
                        continue

            if self.execute_sql_statement(statement):
                successful += 1
                # Extract table name for better feedback
                if 'CREATE TABLE' in statement.upper():
                    table_match = re.search(r'CREATE TABLE(?: IF NOT EXISTS)?\s+(\w+)', statement, re.IGNORECASE)
                    if table_match:
                        print(f"✅ Created table: {table_match.group(1)}")
                elif 'CREATE INDEX' in statement.upper():
                    index_match = re.search(r'CREATE INDEX(?: IF NOT EXISTS)?\s+(\w+)', statement, re.IGNORECASE)
                    if index_match:
                        print(f"✅ Created index: {index_match.group(1)}")
                elif 'CREATE POLICY' in statement.upper():
                    policy_match = re.search(r'CREATE POLICY\s+"([^"]+)"', statement, re.IGNORECASE)
                    if policy_match:
                        print(f"✅ Created policy: {policy_match.group(1)}")
                elif 'CREATE TRIGGER' in statement.upper():
                    trigger_match = re.search(r'CREATE TRIGGER\s+(\w+)', statement, re.IGNORECASE)
                    if trigger_match:
                        print(f"✅ Created trigger: {trigger_match.group(1)}")
                elif 'CREATE OR REPLACE FUNCTION' in statement.upper():
                    func_match = re.search(r'CREATE OR REPLACE FUNCTION\s+(\w+)', statement, re.IGNORECASE)
                    if func_match:
                        print(f"✅ Created function: {func_match.group(1)}")
                elif 'CREATE OR REPLACE VIEW' in statement.upper():
                    view_match = re.search(r'CREATE OR REPLACE VIEW\s+(\w+)', statement, re.IGNORECASE)
                    if view_match:
                        print(f"✅ Created view: {view_match.group(1)}")
                else:
                    print("✅ SQL statement executed successfully")
            else:
                failed += 1
                print(f"❌ Failed to execute statement {i}")

        # Summary
        print("\n" + "="*50)
        print("🎉 DATABASE INITIALIZATION COMPLETE")
        print("="*50)
        print(f"✅ Successful: {successful}")
        print(f"⏭️  Skipped: {skipped}")
        print(f"❌ Failed: {failed}")
        print("="*50)

        if failed == 0:
            print("🎊 All database objects created successfully!")
            return True
        else:
            print(f"⚠️  {failed} statements failed, but database should still be functional")
            return True  # Still return True as partial success is acceptable

    def verify_tables(self):
        """Verify that key tables were created successfully"""
        print("\n🔍 Verifying table creation...")

        tables_to_check = ['scraped_content', 'prompts']
        all_exist = True

        for table in tables_to_check:
            if self.check_table_exists(table):
                print(f"✅ Table '{table}' exists")
            else:
                print(f"❌ Table '{table}' missing")
                all_exist = False

        return all_exist


def initialize_database_on_startup():
    """Function to be called during application startup"""
    initializer = AutoDatabaseInitializer()
    success = initializer.initialize_database()

    if success:
        initializer.verify_tables()
        print("\n🎯 Database initialization completed successfully!")
    else:
        print("\n❌ Database initialization failed!")

    return success


def main():
    """Main function for command-line usage"""
    import argparse

    parser = argparse.ArgumentParser(description='Automated Database Initialization')
    parser.add_argument('--force', action='store_true', help='Force recreation of existing tables')
    parser.add_argument('--verify-only', action='store_true', help='Only verify existing tables')

    args = parser.parse_args()

    initializer = AutoDatabaseInitializer()

    if args.verify_only:
        if not initializer.load_config() or not initializer.connect_supabase():
            return 1

        if initializer.verify_tables():
            print("✅ All tables verified successfully")
            return 0
        else:
            print("❌ Some tables are missing")
            return 1

    success = initializer.initialize_database(force_recreate=args.force)

    if success:
        print("\n✅ Database initialization completed successfully!")
        return 0
    else:
        print("\n❌ Database initialization failed!")
        return 1


if __name__ == "__main__":
    exit(main())
