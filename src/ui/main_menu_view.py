"""Main menu view for role selection."""
import tkinter as tk
from tkinter import messagebox
import logging

from src.logging_config import get_logger


class MainMenuView:
    """Main menu for selecting user role (Admin or Cashier)."""
    
    def __init__(self, root, db_manager, config, on_role_selected):
        """Initialize the main menu view.
        
        Args:
            root: Tkinter root window
            db_manager: Database manager instance
            config: Application configuration
            on_role_selected: Callback function when role is selected (role_type)
        """
        self.root = root
        self.db_manager = db_manager
        self.config = config
        self.on_role_selected = on_role_selected
        self.logger = get_logger(__name__)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main menu UI."""
        # Main frame with gradient-like background
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(expand=True, fill='both')
        
        # Content container
        content_frame = tk.Frame(main_frame, bg='#1a1a2e')
        content_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Title
        title_label = tk.Label(
            content_frame,
            text=self.config.app_title,
            font=('Segoe UI', 28, 'bold'),
            bg='#1a1a2e',
            fg='#ffffff'
        )
        title_label.pack(pady=(0, 5))
        
        # Subtitle
        subtitle_label = tk.Label(
            content_frame,
            text="Point of Sale System",
            font=('Segoe UI', 13),
            bg='#1a1a2e',
            fg='#a0a0a0'
        )
        subtitle_label.pack(pady=(0, 50))
        
        # Role selection label
        role_label = tk.Label(
            content_frame,
            text="Select Your Role",
            font=('Segoe UI', 16, 'bold'),
            bg='#1a1a2e',
            fg='#e0e0e0'
        )
        role_label.pack(pady=(0, 30))
        
        # Cards container
        cards_frame = tk.Frame(content_frame, bg='#1a1a2e')
        cards_frame.pack()
        
        # Admin card
        admin_card = tk.Frame(
            cards_frame,
            bg='#16213e',
            relief='flat',
            bd=0,
            highlightthickness=2,
            highlightbackground='#0f3460',
            highlightcolor='#0f3460'
        )
        admin_card.pack(side='left', padx=15, ipadx=30, ipady=25)
        
        admin_icon = tk.Label(
            admin_card,
            text="     🛡️",
            font=('Segoe UI', 40),
            bg='#16213e',
            fg='#ffffff'
        )
        admin_icon.pack(pady=(10, 10))
        
        admin_btn = tk.Button(
            admin_card,
            text="Admin Login",
            command=lambda: self.select_role('admin'),
            bg='#533483',
            fg='white',
            font=('Segoe UI', 13, 'bold'),
            width=18,
            height=2,
            cursor='hand2',
            relief='flat',
            bd=0,
            activebackground='#6a4c93',
            activeforeground='white'
        )
        admin_btn.pack(pady=(0, 10))
        
        admin_desc = tk.Label(
            admin_card,
            text="Manage products, inventory\nand view reports",
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#a0a0a0',
            justify='center'
        )
        admin_desc.pack(pady=(0, 10))
        
        # Cashier card
        cashier_card = tk.Frame(
            cards_frame,
            bg='#16213e',
            relief='flat',
            bd=0,
            highlightthickness=2,
            highlightbackground='#0f3460',
            highlightcolor='#0f3460'
        )
        cashier_card.pack(side='left', padx=15, ipadx=30, ipady=25)
        
        cashier_icon = tk.Label(
            cashier_card,
            text="🛒",
            font=('Segoe UI', 40),
            bg='#16213e',
            fg='#ffffff'
        )
        cashier_icon.pack(pady=(10, 10))
        
        cashier_btn = tk.Button(
            cashier_card,
            text="Cashier Login",
            command=lambda: self.select_role('cashier'),
            bg='#1976d2',
            fg='white',
            font=('Segoe UI', 13, 'bold'),
            width=18,
            height=2,
            cursor='hand2',
            relief='flat',
            bd=0,
            activebackground='#2196f3',
            activeforeground='white'
        )
        cashier_btn.pack(pady=(0, 10))
        
        cashier_desc = tk.Label(
            cashier_card,
            text="Process sales and\ngenerate bills",
            font=('Segoe UI', 9),
            bg='#16213e',
            fg='#a0a0a0',
            justify='center'
        )
        cashier_desc.pack(pady=(0, 10))
        
        # Footer
        footer_label = tk.Label(
            main_frame,
            text=f"Version {self.config.version}",
            font=('Segoe UI', 8),
            bg='#1a1a2e',
            fg='#666666'
        )
        footer_label.pack(side='bottom', pady=20)
    
    def select_role(self, role_type):
        """Handle role selection.
        
        Args:
            role_type: 'admin' or 'cashier'
        """
        self.logger.info(f"Role selected: {role_type}")
        self.on_role_selected(role_type)
