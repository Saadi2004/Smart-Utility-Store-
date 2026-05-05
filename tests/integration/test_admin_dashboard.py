"""Integration tests for admin dashboard."""
import unittest
import os
import sys
import tkinter as tk
from decimal import Decimal

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from src.config import Config
from src.database.database_manager import DatabaseManager
from src.models.user import User
from src.models.session import Session
from src.ui.admin_dashboard_view import AdminDashboardView


class TestAdminDashboard(unittest.TestCase):
    """Test admin dashboard functionality."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test database."""
        cls.test_db = "test_admin_dashboard.db"
        if os.path.exists(cls.test_db):
            os.remove(cls.test_db)
        
        cls.db_manager = DatabaseManager(cls.test_db)
        cls.db_manager.initialize_database()
        
        # Use existing config
        from src.config import get_config
        cls.config = get_config()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test database."""
        # Close database connection first
        if hasattr(cls, 'db_manager'):
            cls.db_manager.close_connection()
        
        # Small delay to ensure file is released
        import time
        time.sleep(0.1)
        
        if os.path.exists(cls.test_db):
            try:
                os.remove(cls.test_db)
            except PermissionError:
                pass  # File still in use, will be cleaned up later
    
    def test_admin_dashboard_creation(self):
        """Test that admin dashboard can be created."""
        root = tk.Tk()
        
        try:
            admin_user = User(1, "admin", "hash", "admin")
            session = Session(admin_user)
            
            dashboard = AdminDashboardView(root, self.db_manager, self.config, session)
            
            # Verify dashboard components exist
            self.assertIsNotNone(dashboard.product_service)
            self.assertIsNotNone(dashboard.inventory_service)
            self.assertIsNotNone(dashboard.reporting_service)
            self.assertIsNotNone(dashboard.notebook)
            
            # Verify tabs exist
            self.assertEqual(dashboard.notebook.index("end"), 3)  # 3 tabs
        
        finally:
            root.destroy()
    
    def test_product_view_exists(self):
        """Test that product management view is accessible."""
        root = tk.Tk()
        
        try:
            admin_user = User(1, "admin", "hash", "admin")
            session = Session(admin_user)
            
            dashboard = AdminDashboardView(root, self.db_manager, self.config, session)
            
            # Verify product view exists
            self.assertIsNotNone(dashboard.product_view)
            self.assertIsNotNone(dashboard.product_view.product_tree)
        
        finally:
            root.destroy()
    
    def test_inventory_view_exists(self):
        """Test that inventory view is accessible."""
        root = tk.Tk()
        
        try:
            admin_user = User(1, "admin", "hash", "admin")
            session = Session(admin_user)
            
            dashboard = AdminDashboardView(root, self.db_manager, self.config, session)
            
            # Verify inventory view exists
            self.assertIsNotNone(dashboard.inventory_view)
            self.assertIsNotNone(dashboard.inventory_view.inventory_tree)
        
        finally:
            root.destroy()
    
    def test_reports_view_exists(self):
        """Test that reports view is accessible."""
        root = tk.Tk()
        
        try:
            admin_user = User(1, "admin", "hash", "admin")
            session = Session(admin_user)
            
            dashboard = AdminDashboardView(root, self.db_manager, self.config, session)
            
            # Verify reports view exists
            self.assertIsNotNone(dashboard.reports_view)
            self.assertIsNotNone(dashboard.reports_view.history_tree)
        
        finally:
            root.destroy()


if __name__ == '__main__':
    unittest.main()
