"""
Database Manager for Smart Utility Store & Billing Management System

Handles database connection management, initialization, query execution,
and transaction support.
"""

import sqlite3
import os
from typing import List, Dict, Any, Optional
from contextlib import contextmanager


class Transaction:
    """Represents a database transaction context"""
    
    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection
        self.is_active = True
    
    def commit(self) -> bool:
        """Commit the transaction"""
        if self.is_active:
            self.connection.commit()
            self.is_active = False
            return True
        return False
    
    def rollback(self) -> bool:
        """Rollback the transaction"""
        if self.is_active:
            self.connection.rollback()
            self.is_active = False
            return True
        return False


class DatabaseManager:
    """
    Manages database connections and operations for the POS system.
    
    Provides methods for:
    - Connection management
    - Database initialization
    - Query execution
    - Transaction management
    """
    
    def __init__(self, db_path: str = "pos_system.db"):
        """
        Initialize the DatabaseManager.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None
    
    def get_connection(self) -> sqlite3.Connection:
        """
        Get or create a database connection.
        
        Returns:
            sqlite3.Connection: Active database connection
        """
        if self._connection is None:
            self._connection = sqlite3.connect(self.db_path)
            self._connection.row_factory = sqlite3.Row
            # Enable foreign key constraints
            self._connection.execute("PRAGMA foreign_keys = ON")
        return self._connection
    
    def close_connection(self) -> None:
        """Close the database connection if open"""
        if self._connection is not None:
            self._connection.close()
            self._connection = None
    
    def needs_initialization(self) -> bool:
        """
        Check if the database needs initialization.
        
        Returns:
            bool: True if database doesn't exist or is empty, False otherwise
        """
        # Check if database file exists
        if not os.path.exists(self.db_path):
            return True
        
        # Check if database has tables
        try:
            connection = self.get_connection()
            cursor = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            )
            result = cursor.fetchone()
            return result is None
        except Exception:
            return True
    
    def initialize_database(self) -> bool:
        """
        Initialize the database schema.
        
        Creates all tables and indexes if they don't exist.
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            # Get the schema file path
            schema_path = os.path.join(
                os.path.dirname(__file__),
                'schema.sql'
            )
            
            # Read the schema SQL
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
            
            # Execute the schema
            connection = self.get_connection()
            connection.executescript(schema_sql)
            connection.commit()
            
            return True
        except Exception as e:
            print(f"Database initialization error: {e}")
            return False
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results.
        
        Args:
            query: SQL SELECT query
            params: Query parameters (tuple)
        
        Returns:
            List[Dict[str, Any]]: List of rows as dictionaries
        """
        connection = self.get_connection()
        cursor = connection.execute(query, params)
        
        # Convert rows to dictionaries
        columns = [description[0] for description in cursor.description]
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        
        return results
    
    def execute_command(self, command: str, params: tuple = (), auto_commit: bool = True) -> int:
        """
        Execute an INSERT, UPDATE, or DELETE command.
        
        Args:
            command: SQL command (INSERT, UPDATE, DELETE)
            params: Command parameters (tuple)
            auto_commit: Whether to automatically commit (default True)
        
        Returns:
            int: Number of affected rows or last inserted row ID for INSERT
        """
        connection = self.get_connection()
        cursor = connection.execute(command, params)
        
        if auto_commit:
            connection.commit()
        
        # For INSERT, return the last inserted row ID
        if command.strip().upper().startswith('INSERT'):
            return cursor.lastrowid
        
        # For UPDATE/DELETE, return number of affected rows
        return cursor.rowcount
    
    def begin_transaction(self) -> Transaction:
        """
        Begin a new database transaction.
        
        Returns:
            Transaction: Transaction object for commit/rollback
        """
        connection = self.get_connection()
        # SQLite starts a transaction automatically on first write
        # We just need to return a Transaction object
        return Transaction(connection)
    
    def commit_transaction(self, transaction: Transaction) -> bool:
        """
        Commit a transaction.
        
        Args:
            transaction: Transaction to commit
        
        Returns:
            bool: True if successful, False otherwise
        """
        return transaction.commit()
    
    def rollback_transaction(self, transaction: Transaction) -> bool:
        """
        Rollback a transaction.
        
        Args:
            transaction: Transaction to rollback
        
        Returns:
            bool: True if successful, False otherwise
        """
        return transaction.rollback()
    
    @contextmanager
    def transaction(self):
        """
        Context manager for transactions.
        
        Usage:
            with db_manager.transaction():
                # perform database operations
                # automatically commits on success, rolls back on exception
        """
        trans = self.begin_transaction()
        try:
            yield trans
            self.commit_transaction(trans)
        except Exception:
            self.rollback_transaction(trans)
            raise
