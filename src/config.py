"""Configuration management for the POS system."""
import configparser
import os
from decimal import Decimal


class Config:
    """Application configuration manager."""
    
    def __init__(self, config_file='config.ini'):
        """Initialize configuration from file.
        
        Args:
            config_file: Path to the configuration file
        """
        self.config = configparser.ConfigParser()
        
        # Check if config file exists
        if not os.path.exists(config_file):
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        self.config.read(config_file)
    
    @property
    def database_path(self) -> str:
        """Get the database file path."""
        return self.config.get('Database', 'database_path', fallback='pos_system.db')
    
    @property
    def tax_rate(self) -> Decimal:
        """Get the tax rate as a decimal (e.g., 10.0 becomes 0.10)."""
        rate = self.config.getfloat('Tax', 'tax_rate', fallback=10.0)
        return Decimal(str(rate / 100))
    
    @property
    def store_name(self) -> str:
        """Get the store name."""
        return self.config.get('Store', 'store_name', fallback='Smart Utility Store')
    
    @property
    def store_address(self) -> str:
        """Get the store address."""
        return self.config.get('Store', 'store_address', fallback='')
    
    @property
    def store_phone(self) -> str:
        """Get the store phone number."""
        return self.config.get('Store', 'store_phone', fallback='')
    
    @property
    def store_email(self) -> str:
        """Get the store email."""
        return self.config.get('Store', 'store_email', fallback='')
    
    @property
    def app_title(self) -> str:
        """Get the application title."""
        return self.config.get('Application', 'app_title', fallback='Smart Utility POS System')
    
    @property
    def version(self) -> str:
        """Get the application version."""
        return self.config.get('Application', 'version', fallback='1.0.0')
    
    @property
    def log_file(self) -> str:
        """Get the log file path."""
        return self.config.get('Logging', 'log_file', fallback='pos_system.log')
    
    @property
    def log_level(self) -> str:
        """Get the log level."""
        return self.config.get('Logging', 'log_level', fallback='INFO')


# Global configuration instance
_config_instance = None


def get_config(config_file='config.ini') -> Config:
    """Get the global configuration instance.
    
    Args:
        config_file: Path to the configuration file
        
    Returns:
        Config instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(config_file)
    return _config_instance
