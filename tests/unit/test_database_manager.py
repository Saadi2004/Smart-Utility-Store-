"""
Unit tests for DatabaseManager class

Tests database connection management, initialization, query execution,
and transaction support.
"""

import unittest
import os
import tempfile
from src.database import DatabaseManager


class TestDatabaseManager(unittest.TestCase):
    """Test cases for DatabaseManager"""
    
    def setUp(self):
        """Set up test database before each test"""
        # Create a temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db_path = self.temp_db.name
        self.db_manager = DatabaseManager(self.db_path)
    
    def tearDown(self):
        """Clean up after each test"""
        self.db_manager.close_connection()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def test_get_connection_creates_connection(self):
        """Test that get_connection creates a valid connection"""
        connection = self.db_manager.get_connection()
        self.assertIsNotNone(connection)
        
        # Test that connection works
        cursor = connection.execute("SELECT 1")
        result = cursor.fetchone()
        self.assertEqual(result[0], 1)
    
    def test_get_connection_reuses_existing_connection(self):
        """Test that get_connection returns the same connection"""
        conn1 = self.db_manager.get_connection()
        conn2 = self.db_manager.get_connection()
        self.assertIs(conn1, conn2)
    
    def test_initialize_database_creates_tables(self):
        """Test that initialize_database creates all required tables"""
        result = self.db_manager.initialize_database()
        self.assertTrue(result)
        
        # Check that tables exist
        tables = self.db_manager.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        table_names = [table['name'] for table in tables]
        
        self.assertIn('users', table_names)
        self.assertIn('products', table_names)
        self.assertIn('sales', table_names)
        self.assertIn('sale_items', table_names)
    
    def test_initialize_database_creates_indexes(self):
        """Test that initialize_database creates performance indexes"""
        self.db_manager.initialize_database()
        
        # Check that indexes exist
        indexes = self.db_manager.execute_query(
            "SELECT name FROM sqlite_master WHERE type='index'"
        )
        index_names = [index['name'] for index in indexes]
        
        self.assertIn('idx_products_name', index_names)
        self.assertIn('idx_products_category', index_names)
        self.assertIn('idx_sales_date', index_names)
        self.assertIn('idx_sales_cashier', index_names)
        self.assertIn('idx_sale_items_sale', index_names)
    
    def test_execute_query_returns_results(self):
        """Test that execute_query returns query results as dictionaries"""
        self.db_manager.initialize_database()
        
        # Insert test data
        self.db_manager.execute_command(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ('testuser', 'hash123', 'admin')
        )
        
        # Query the data
        results = self.db_manager.execute_query(
            "SELECT username, role FROM users WHERE username = ?",
            ('testuser',)
        )
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['username'], 'testuser')
        self.assertEqual(results[0]['role'], 'admin')
    
    def test_execute_command_insert_returns_row_id(self):
        """Test that execute_command returns last inserted row ID for INSERT"""
        self.db_manager.initialize_database()
        
        row_id = self.db_manager.execute_command(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ('testuser', 'hash123', 'cashier')
        )
        
        self.assertIsInstance(row_id, int)
        self.assertGreater(row_id, 0)
        
        # Verify the insert
        results = self.db_manager.execute_query(
            "SELECT user_id FROM users WHERE username = ?",
            ('testuser',)
        )
        self.assertEqual(results[0]['user_id'], row_id)
    
    def test_execute_command_update_returns_affected_rows(self):
        """Test that execute_command returns affected row count for UPDATE"""
        self.db_manager.initialize_database()
        
        # Insert test data
        self.db_manager.execute_command(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ('testuser', 'hash123', 'cashier')
        )
        
        # Update the data
        affected = self.db_manager.execute_command(
            "UPDATE users SET role = ? WHERE username = ?",
            ('admin', 'testuser')
        )
        
        self.assertEqual(affected, 1)
    
    def test_execute_command_delete_returns_affected_rows(self):
        """Test that execute_command returns affected row count for DELETE"""
        self.db_manager.initialize_database()
        
        # Insert test data
        self.db_manager.execute_command(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ('testuser', 'hash123', 'cashier')
        )
        
        # Delete the data
        affected = self.db_manager.execute_command(
            "DELETE FROM users WHERE username = ?",
            ('testuser',)
        )
        
        self.assertEqual(affected, 1)
    
    def test_transaction_commit_persists_changes(self):
        """Test that committing a transaction persists changes"""
        self.db_manager.initialize_database()
        
        transaction = self.db_manager.begin_transaction()
        
        # Insert data within transaction
        self.db_manager.execute_command(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ('testuser', 'hash123', 'admin')
        )
        
        # Commit transaction
        result = self.db_manager.commit_transaction(transaction)
        self.assertTrue(result)
        
        # Verify data persists
        results = self.db_manager.execute_query(
            "SELECT username FROM users WHERE username = ?",
            ('testuser',)
        )
        self.assertEqual(len(results), 1)
    
    def test_transaction_rollback_discards_changes(self):
        """Test that rolling back a transaction discards changes"""
        self.db_manager.initialize_database()
        
        transaction = self.db_manager.begin_transaction()
        
        # Insert data within transaction
        self.db_manager.get_connection().execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ('testuser', 'hash123', 'admin')
        )
        
        # Rollback transaction
        result = self.db_manager.rollback_transaction(transaction)
        self.assertTrue(result)
        
        # Verify data was not persisted
        results = self.db_manager.execute_query(
            "SELECT username FROM users WHERE username = ?",
            ('testuser',)
        )
        self.assertEqual(len(results), 0)
    
    def test_transaction_context_manager_commits_on_success(self):
        """Test that transaction context manager commits on success"""
        self.db_manager.initialize_database()
        
        with self.db_manager.transaction():
            self.db_manager.execute_command(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                ('testuser', 'hash123', 'admin')
            )
        
        # Verify data persists
        results = self.db_manager.execute_query(
            "SELECT username FROM users WHERE username = ?",
            ('testuser',)
        )
        self.assertEqual(len(results), 1)
    
    def test_transaction_context_manager_rolls_back_on_exception(self):
        """Test that transaction context manager rolls back on exception"""
        self.db_manager.initialize_database()
        
        try:
            with self.db_manager.transaction():
                self.db_manager.execute_command(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    ('testuser', 'hash123', 'admin'),
                    auto_commit=False
                )
                # Simulate an error
                raise ValueError("Test error")
        except ValueError:
            pass
        
        # Verify data was not persisted
        results = self.db_manager.execute_query(
            "SELECT username FROM users WHERE username = ?",
            ('testuser',)
        )
        self.assertEqual(len(results), 0)
    
    def test_foreign_key_constraints_enabled(self):
        """Test that foreign key constraints are enforced"""
        self.db_manager.initialize_database()
        
        # Try to insert a sale with non-existent cashier_id
        with self.assertRaises(Exception):
            self.db_manager.execute_command(
                "INSERT INTO sales (bill_number, cashier_id, subtotal, tax_amount, total) "
                "VALUES (?, ?, ?, ?, ?)",
                ('BILL001', 999, 100.00, 10.00, 110.00)
            )
    
    def test_close_connection_closes_connection(self):
        """Test that close_connection properly closes the connection"""
        connection = self.db_manager.get_connection()
        self.assertIsNotNone(connection)
        
        self.db_manager.close_connection()
        
        # After closing, _connection should be None
        self.assertIsNone(self.db_manager._connection)


if __name__ == '__main__':
    unittest.main()
