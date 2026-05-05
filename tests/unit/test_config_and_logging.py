"""Unit tests for configuration and logging modules."""
import unittest
import os
import tempfile
import shutil
from decimal import Decimal

from src.config import Config
from src.logging_config import setup_logging, get_logger


class TestConfig(unittest.TestCase):
    """Test cases for the Config class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary config file
        self.test_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.test_dir, 'test_config.ini')
        
        with open(self.config_file, 'w') as f:
            f.write("""[Database]
database_path = test.db

[Tax]
tax_rate = 15.0

[Store]
store_name = Test Store
store_address = 123 Test St
store_phone = 555-1234
store_email = test@test.com

[Application]
app_title = Test POS
version = 2.0.0

[Logging]
log_file = test.log
log_level = DEBUG
""")
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir)
    
    def test_config_loads_successfully(self):
        """Test that configuration loads from file."""
        config = Config(self.config_file)
        self.assertIsNotNone(config)
    
    def test_database_path(self):
        """Test database path configuration."""
        config = Config(self.config_file)
        self.assertEqual(config.database_path, 'test.db')
    
    def test_tax_rate(self):
        """Test tax rate configuration and conversion."""
        config = Config(self.config_file)
        # Tax rate should be converted from percentage to decimal
        self.assertEqual(config.tax_rate, Decimal('0.15'))
    
    def test_store_information(self):
        """Test store information configuration."""
        config = Config(self.config_file)
        self.assertEqual(config.store_name, 'Test Store')
        self.assertEqual(config.store_address, '123 Test St')
        self.assertEqual(config.store_phone, '555-1234')
        self.assertEqual(config.store_email, 'test@test.com')
    
    def test_application_settings(self):
        """Test application settings configuration."""
        config = Config(self.config_file)
        self.assertEqual(config.app_title, 'Test POS')
        self.assertEqual(config.version, '2.0.0')
    
    def test_logging_settings(self):
        """Test logging settings configuration."""
        config = Config(self.config_file)
        self.assertEqual(config.log_file, 'test.log')
        self.assertEqual(config.log_level, 'DEBUG')
    
    def test_missing_config_file_raises_error(self):
        """Test that missing config file raises FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            Config('nonexistent.ini')
    
    def test_default_values(self):
        """Test that default values are used when keys are missing."""
        # Create config with minimal content
        minimal_config = os.path.join(self.test_dir, 'minimal.ini')
        with open(minimal_config, 'w') as f:
            f.write("[Database]\n[Tax]\n[Store]\n[Application]\n[Logging]\n")
        
        config = Config(minimal_config)
        
        # Should use default values
        self.assertEqual(config.database_path, 'pos_system.db')
        self.assertEqual(config.tax_rate, Decimal('0.10'))
        self.assertEqual(config.store_name, 'Smart Utility Store')
        self.assertEqual(config.app_title, 'Smart Utility POS System')
        self.assertEqual(config.log_level, 'INFO')


class TestLogging(unittest.TestCase):
    """Test cases for logging configuration."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.log_file = os.path.join(self.test_dir, 'test.log')
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Close all logging handlers to release file locks
        import logging
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)
        
        # Now we can safely remove the directory
        shutil.rmtree(self.test_dir)
    
    def test_logging_setup(self):
        """Test that logging can be set up."""
        setup_logging(self.log_file, 'INFO')
        
        # Log file should be created
        self.assertTrue(os.path.exists(self.log_file))
    
    def test_logger_writes_to_file(self):
        """Test that logger writes messages to file."""
        setup_logging(self.log_file, 'INFO')
        logger = get_logger('test')
        
        test_message = 'Test log message'
        logger.info(test_message)
        
        # Read log file and verify message was written
        with open(self.log_file, 'r') as f:
            content = f.read()
            self.assertIn(test_message, content)
    
    def test_log_level_filtering(self):
        """Test that log level filtering works."""
        setup_logging(self.log_file, 'WARNING')
        logger = get_logger('test')
        
        # INFO should not be logged
        logger.info('This should not appear')
        
        # WARNING should be logged
        logger.warning('This should appear')
        
        with open(self.log_file, 'r') as f:
            content = f.read()
            self.assertNotIn('This should not appear', content)
            self.assertIn('This should appear', content)


if __name__ == '__main__':
    unittest.main()
