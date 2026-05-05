"""Main entry point for the Smart Utility POS System."""
import sys
import os
import tkinter as tk
from tkinter import messagebox
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.config import get_config
from src.logging_config import setup_logging, get_logger
from src.database.database_manager import DatabaseManager
from src.database.init_data import initialize_database_data
from src.ui.login_view import LoginView


def initialize_application():
    """Initialize the application on first startup.
    
    Returns:
        tuple: (config, db_manager, logger)
    """
    try:
        # Load configuration
        config = get_config()
        
        # Setup logging
        setup_logging(config.log_file, config.log_level)
        logger = get_logger(__name__)
        
        logger.info("=" * 60)
        logger.info(f"Starting {config.app_title} v{config.version}")
        logger.info("=" * 60)
        
        # Initialize database
        db_manager = DatabaseManager(config.database_path)
        
        # Check if database needs initialization
        if db_manager.needs_initialization():
            logger.info("Database not found. Initializing new database...")
            db_manager.initialize_database()
            logger.info("Database schema created successfully")
            
            # Initialize default data
            logger.info("Creating default users and sample data...")
            initialize_database_data(db_manager)
            logger.info("Default data initialized successfully")
        else:
            logger.info(f"Database loaded from: {config.database_path}")
        
        return config, db_manager, logger
        
    except FileNotFoundError as e:
        messagebox.showerror(
            "Configuration Error",
            f"Configuration file not found: {e}\n\n"
            "Please ensure config.ini exists in the application directory."
        )
        sys.exit(1)
    except Exception as e:
        messagebox.showerror(
            "Initialization Error",
            f"Failed to initialize application: {e}\n\n"
            "Please check the log file for details."
        )
        if 'logger' in locals():
            logger.exception("Application initialization failed")
        sys.exit(1)


def main():
    """Main application entry point."""
    # Initialize application
    config, db_manager, logger = initialize_application()
    
    try:
        # Create main window
        root = tk.Tk()
        root.title(config.app_title)
        
        # Maximize window (not fullscreen - taskbar and title bar remain visible)
        # For Windows, use 'zoomed' state
        # For Linux/Mac, use different approach
        try:
            # Try Windows method first
            root.state('zoomed')
        except:
            # Fallback for other OS
            # Get screen dimensions
            screen_width = root.winfo_screenwidth()
            screen_height = root.winfo_screenheight()
            
            # Set to full screen size (will respect taskbar automatically)
            root.geometry(f"{screen_width}x{screen_height}+0+0")
        
        # Make window resizable
        root.resizable(True, True)
        
        # Handle window close event
        def on_closing():
            """Handle application shutdown."""
            logger.info("Application shutdown requested")
            if messagebox.askokcancel("Quit", "Do you want to quit?"):
                logger.info("Application closing")
                root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Show main menu
        show_main_menu(root, db_manager, config, logger)
        
        # Start the application
        logger.info("Application started successfully")
        root.mainloop()
        
    except Exception as e:
        logger.exception("Unexpected error in main application")
        messagebox.showerror(
            "Application Error",
            f"An unexpected error occurred: {e}\n\n"
            "The application will now close."
        )
        sys.exit(1)
    finally:
        logger.info("Application terminated")


def show_main_menu(root, db_manager, config, logger):
    """Show the main menu for role selection.
    
    Args:
        root: Tkinter root window
        db_manager: Database manager instance
        config: Application configuration
        logger: Logger instance
    """
    from src.ui.main_menu_view import MainMenuView
    
    # Clear window
    for widget in root.winfo_children():
        widget.destroy()
    
    # Callback for role selection
    def on_role_selected(role_type):
        """Handle role selection and show login screen."""
        logger.info(f"Role selected: {role_type}")
        show_login_screen(root, db_manager, config, logger, role_type)
    
    # Create main menu
    MainMenuView(root, db_manager, config, on_role_selected)


def show_login_screen(root, db_manager, config, logger, role_type):
    """Show login screen for selected role.
    
    Args:
        root: Tkinter root window
        db_manager: Database manager instance
        config: Application configuration
        logger: Logger instance
        role_type: 'admin' or 'cashier'
    """
    # Clear window
    for widget in root.winfo_children():
        widget.destroy()
    
    # Callback for logout
    def on_logout():
        """Handle logout and return to main menu."""
        logger.info("Returning to main menu")
        show_main_menu(root, db_manager, config, logger)
    
    # Create login view with role filter
    LoginView(root, db_manager, config, role_type, on_logout)


if __name__ == "__main__":
    main()
