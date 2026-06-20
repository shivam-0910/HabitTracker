"""
Database Manager - Handles SQLite connections and initialization
"""
import sqlite3
import os
from contextlib import contextmanager
from config.settings import DB_PATH, BASE_DIR


class DatabaseManager:
    """Singleton database manager for SQLite operations"""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize database connection"""
        if self._connection is None:
            self._connection = sqlite3.connect(
                DB_PATH, 
                check_same_thread=False,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
            )
            self._connection.row_factory = sqlite3.Row
            # Enable foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")
    
    @contextmanager
    def get_cursor(self):
        """Context manager for database cursor"""
        cursor = self._connection.cursor()
        try:
            yield cursor
            self._connection.commit()
        except Exception as e:
            self._connection.rollback()
            raise e
        finally:
            cursor.close()
    
    def initialize(self):
        """Initialize database with schema"""
        schema_path = os.path.join(BASE_DIR, 'database', 'schema.sql')
        
        if not os.path.exists(schema_path):
            raise FileNotFoundError(f"Schema file not found: {schema_path}")
        
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        with self.get_cursor() as cursor:
            cursor.executescript(schema_sql)
        
        print(f"✅ Database initialized at: {DB_PATH}")
    
    def execute(self, query, params=None):
        """Execute a single query"""
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
    
    def execute_many(self, query, params_list):
        """Execute query with multiple parameter sets"""
        with self.get_cursor() as cursor:
            cursor.executemany(query, params_list)
    
    def fetch_one(self, query, params=None):
        """Fetch single row"""
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchone()
    
    def fetch_all(self, query, params=None):
        """Fetch all rows"""
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
    
    def insert(self, query, params):
        """Insert and return last row id"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.lastrowid
    
    def close(self):
        """Close database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None
            print("🔒 Database connection closed")


# Convenience function
def get_db():
    """Get database manager instance"""
    return DatabaseManager()