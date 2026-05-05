"""Admin dashboard view for the POS system."""
import tkinter as tk
from tkinter import ttk, messagebox
import logging

from src.services.product_service import ProductService
from src.services.inventory_service import InventoryService
from src.services.reporting_service import ReportingService
from src.database.product_repository import ProductRepository
from src.database.sale_repository import SaleRepository
from src.logging_config import get_logger


class AdminDashboardView:
    """Admin dashboard with tabs for products, inventory, and reports."""
    
    def __init__(self, root, db_manager, config, session, on_logout=None):
        """Initialize the admin dashboard.
        
        Args:
            root: Tkinter root window
            db_manager: Database manager instance
            config: Application configuration
            session: Current user session
            on_logout: Optional callback for logout action
        """
        self.root = root
        self.db_manager = db_manager
        self.config = config
        self.session = session
        self.on_logout = on_logout
        self.logger = get_logger(__name__)
        
        # Initialize services
        product_repo = ProductRepository(db_manager)
        sale_repo = SaleRepository(db_manager)
        self.product_service = ProductService(product_repo)
        self.inventory_service = InventoryService(product_repo)
        
        # Initialize customer service for credit sales
        from src.database.customer_repository import CustomerRepository
        from src.services.customer_service import CustomerService
        customer_repo = CustomerRepository(db_manager)
        self.customer_service = CustomerService(customer_repo, sale_repo)
        
        self.reporting_service = ReportingService(db_manager, self.customer_service)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the admin dashboard UI."""
        # Main container
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill='both', expand=True)
        
        # Header
        self.create_header(main_frame)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        from src.ui.product_management_view import ProductManagementView
        from src.ui.inventory_view import InventoryView
        from src.ui.reports_view import ReportsView
        from src.ui.transaction_history_view import TransactionHistoryView
        
        # Products tab
        products_frame = tk.Frame(self.notebook)
        self.notebook.add(products_frame, text='Products')
        self.product_view = ProductManagementView(
            products_frame, self.product_service, self.logger
        )
        
        # Inventory tab
        inventory_frame = tk.Frame(self.notebook)
        self.notebook.add(inventory_frame, text='Inventory')
        self.inventory_view = InventoryView(
            inventory_frame, self.product_service, self.inventory_service, self.logger
        )
        
        # Transaction History tab
        transactions_frame = tk.Frame(self.notebook)
        self.notebook.add(transactions_frame, text='Transactions')
        self.transaction_view = TransactionHistoryView(
            transactions_frame, self.reporting_service, self.logger
        )
        
        # Reports tab
        reports_frame = tk.Frame(self.notebook)
        self.notebook.add(reports_frame, text='Reports')
        self.reports_view = ReportsView(
            reports_frame, self.reporting_service, self.logger
        )
    
    def create_header(self, parent):
        """Create header with title and buttons."""
        header_frame = tk.Frame(parent, bg='#673AB7', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text=f"Admin Dashboard - {self.session.user.username}",
            font=('Arial', 16, 'bold'),
            bg='#673AB7',
            fg='white'
        )
        title_label.pack(side='left', padx=20, pady=15)
        
        # Exit button
        exit_btn = tk.Button(
            header_frame,
            text="Exit",
            command=self.handle_logout,
            bg='#f44336',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        exit_btn.pack(side='right', padx=(5, 20), pady=15)
        
        # Back to Main Menu button
        back_btn = tk.Button(
            header_frame,
            text="← Back to Main Menu",
            command=self.handle_back_to_menu,
            bg='#FF9800',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        back_btn.pack(side='right', padx=5, pady=15)
        
        # Manage Users button
        users_btn = tk.Button(
            header_frame,
            text="👥 Manage Users",
            command=self.handle_manage_users,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        users_btn.pack(side='right', padx=5, pady=15)
        
        # Change Password button
        change_pwd_btn = tk.Button(
            header_frame,
            text="🔑 Change Password",
            command=self.handle_change_password,
            bg='#2196F3',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        change_pwd_btn.pack(side='right', padx=5, pady=15)
        
        # Customer Ledger button
        ledger_btn = tk.Button(
            header_frame,
            text="💳 Customer Ledger",
            command=self.open_customer_ledger,
            bg='#009688',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        ledger_btn.pack(side='right', padx=5, pady=15)
        
        # Reset System button
        reset_btn = tk.Button(
            header_frame,
            text="⚠ Reset System",
            command=self.handle_reset_system,
            bg='#D32F2F',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        reset_btn.pack(side='right', padx=5, pady=15)
    
    def handle_back_to_menu(self):
        """Handle back to main menu."""
        confirm = messagebox.askyesno(
            "Back to Main Menu",
            "Are you sure you want to go back to the main menu?"
        )
        
        if confirm:
            self.logger.info(f"Admin {self.session.user.username} returned to main menu")
            
            # Call logout callback if provided (it returns to main menu)
            if self.on_logout:
                self.on_logout()
            else:
                # Fallback to quit if no callback
                messagebox.showinfo("Back to Menu", "Returning to main menu")
                self.root.quit()
    
    def handle_logout(self):
        """Handle logout and exit application."""
        confirm = messagebox.askyesno(
            "Exit Application",
            "Are you sure you want to exit the application?"
        )
        
        if confirm:
            self.logger.info(f"Admin {self.session.user.username} exiting application")
            self.logger.info("Application closing")
            self.root.destroy()
    
    def handle_manage_users(self):
        """Open user management window."""
        from src.ui.user_management_view import UserManagementView
        from src.services.user_management_service import UserManagementService
        from src.services.authentication_service import AuthenticationService
        from src.database.user_repository import UserRepository
        
        # Create new window
        user_window = tk.Toplevel(self.root)
        user_window.title("User Management")
        
        # Calculate 70% of screen size
        screen_width = user_window.winfo_screenwidth()
        screen_height = user_window.winfo_screenheight()
        window_width = int(screen_width * 0.7)
        window_height = int(screen_height * 0.7)
        
        # Center the window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        user_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Create services
        user_repo = UserRepository(self.db_manager)
        auth_service = AuthenticationService(user_repo)
        user_mgmt_service = UserManagementService(user_repo, auth_service)
        
        # Create view
        UserManagementView(user_window, self.db_manager, self.config, self.session, user_mgmt_service)
    
    def handle_change_password(self):
        """Open change password dialog for current user."""
        from src.services.user_management_service import UserManagementService
        from src.services.authentication_service import AuthenticationService
        from src.database.user_repository import UserRepository
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Change Password")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Header
        header_frame = tk.Frame(dialog, bg='#2196F3', padx=20, pady=15)
        header_frame.pack(fill='x')
        
        tk.Label(
            header_frame,
            text=f"Change Password - {self.session.user.username}",
            font=('Arial', 14, 'bold'),
            bg='#2196F3',
            fg='white'
        ).pack()
        
        # Form frame
        form_frame = tk.Frame(dialog, padx=30, pady=20)
        form_frame.pack()
        
        tk.Label(form_frame, text="Current Password:", font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5)
        current_pwd_entry = tk.Entry(form_frame, width=30, font=('Arial', 10), show='*')
        current_pwd_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        current_pwd_entry.focus()
        
        tk.Label(form_frame, text="New Password:", font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5)
        new_pwd_entry = tk.Entry(form_frame, width=30, font=('Arial', 10), show='*')
        new_pwd_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        tk.Label(form_frame, text="Confirm New Password:", font=('Arial', 10)).grid(row=2, column=0, sticky='w', pady=5)
        confirm_pwd_entry = tk.Entry(form_frame, width=30, font=('Arial', 10), show='*')
        confirm_pwd_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        def change_password():
            current_pwd = current_pwd_entry.get()
            new_pwd = new_pwd_entry.get()
            confirm_pwd = confirm_pwd_entry.get()
            
            # Validate
            if not current_pwd:
                messagebox.showerror("Error", "Please enter your current password")
                return
            
            if not new_pwd:
                messagebox.showerror("Error", "Please enter a new password")
                return
            
            if len(new_pwd) < 4:
                messagebox.showerror("Error", "Password must be at least 4 characters")
                return
            
            if new_pwd != confirm_pwd:
                messagebox.showerror("Error", "New passwords do not match")
                return
            
            if current_pwd == new_pwd:
                messagebox.showerror("Error", "New password must be different from current password")
                return
            
            try:
                # Create services
                user_repo = UserRepository(self.db_manager)
                auth_service = AuthenticationService(user_repo)
                user_mgmt_service = UserManagementService(user_repo, auth_service)
                
                # Change password
                user_mgmt_service.change_password(self.session.user, current_pwd, new_pwd)
                
                self.logger.info(f"Password changed successfully for user {self.session.user.username}")
                
                messagebox.showinfo(
                    "Password Changed",
                    "Your password has been changed successfully!"
                )
                
                dialog.destroy()
            
            except Exception as e:
                self.logger.error(f"Failed to change password: {e}")
                messagebox.showerror("Change Failed", f"Failed to change password: {e}")
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=15)
        
        change_btn = tk.Button(
            btn_frame,
            text="Change Password",
            command=change_password,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=8
        )
        change_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            bg='#757575',
            fg='white',
            font=('Arial', 10),
            padx=20,
            pady=8
        )
        cancel_btn.pack(side='left', padx=5)
        
        # Auto-size dialog
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(width, height)
        
        # Center dialog
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")

    def open_customer_ledger(self):
        """Open the customer ledger view"""
        # Clear current view
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create customer ledger view
        from src.ui.customer_ledger_view import CustomerLedgerView
        
        def on_back():
            # Clear ledger view
            for widget in self.root.winfo_children():
                widget.destroy()
            # Recreate admin dashboard
            self.__init__(self.root, self.db_manager, self.config, self.session, self.on_logout)
        
        ledger_view = CustomerLedgerView(
            self.root,
            self.customer_service,
            self.session.user.user_id,
            on_back=on_back
        )
        ledger_view.pack(fill='both', expand=True)

    def handle_reset_system(self):
        """Handle system reset - show dialog to select what to reset."""
        # Create selection dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("System Reset")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Main container with reduced padding
        main_frame = tk.Frame(dialog, padx=15, pady=15, bg='white')
        main_frame.pack(fill='both', expand=True)
        
        # Compact warning header
        warning_frame = tk.Frame(main_frame, bg='#FFF3CD', relief='flat', borderwidth=0)
        warning_frame.pack(fill='x', pady=(0, 12))
        
        warning_inner = tk.Frame(warning_frame, bg='#FFF3CD')
        warning_inner.pack(pady=8, padx=10)
        
        tk.Label(
            warning_inner,
            text="⚠ System Reset",
            font=('Arial', 11, 'bold'),
            bg='#FFF3CD',
            fg='#856404'
        ).pack()
        
        tk.Label(
            warning_inner,
            text="Select data to delete (cannot be undone)",
            font=('Arial', 8),
            bg='#FFF3CD',
            fg='#856404'
        ).pack()
        
        # Options section with compact styling
        options_frame = tk.Frame(main_frame, bg='white')
        options_frame.pack(fill='both', expand=True, pady=(0, 12))
        
        # Checkboxes for each option
        self.reset_sales_var = tk.BooleanVar(value=False)
        self.reset_products_var = tk.BooleanVar(value=False)
        self.reset_customers_var = tk.BooleanVar(value=False)
        self.reset_users_var = tk.BooleanVar(value=False)
        self.reset_complete_var = tk.BooleanVar(value=False)
        
        # Compact checkbox style
        def create_option(parent, text, desc, var, cmd=None):
            frame = tk.Frame(parent, bg='#FAFAFA', relief='flat', borderwidth=0)
            frame.pack(fill='x', pady=1)
            
            inner = tk.Frame(frame, bg='#FAFAFA')
            inner.pack(fill='x', padx=8, pady=5)
            
            tk.Checkbutton(
                inner,
                text=text,
                variable=var,
                font=('Arial', 9),
                bg='#FAFAFA',
                activebackground='#FAFAFA',
                command=cmd
            ).pack(anchor='w')
            
            tk.Label(
                inner,
                text=desc,
                font=('Arial', 7),
                fg='#888888',
                bg='#FAFAFA'
            ).pack(anchor='w', padx=20)
        
        # Individual options
        create_option(
            options_frame,
            "Delete Sales Records",
            "All transaction history",
            self.reset_sales_var,
            lambda: self.reset_complete_var.set(False)
        )
        
        create_option(
            options_frame,
            "Delete Products",
            "All inventory items",
            self.reset_products_var,
            lambda: self.reset_complete_var.set(False)
        )
        
        create_option(
            options_frame,
            "Delete Customers & Ledgers",
            "All customer data and balances",
            self.reset_customers_var,
            lambda: self.reset_complete_var.set(False)
        )
        
        create_option(
            options_frame,
            "Reset Users",
            "Remove custom users, keep defaults",
            self.reset_users_var,
            lambda: self.reset_complete_var.set(False)
        )
        
        # Separator line
        tk.Frame(options_frame, height=1, bg='#E0E0E0').pack(fill='x', pady=6)
        
        # Complete reset option - more prominent
        complete_frame = tk.Frame(options_frame, bg='#FFEBEE', relief='flat', borderwidth=0)
        complete_frame.pack(fill='x', pady=1)
        
        complete_inner = tk.Frame(complete_frame, bg='#FFEBEE')
        complete_inner.pack(fill='x', padx=8, pady=5)
        
        def toggle_complete_reset():
            if self.reset_complete_var.get():
                self.reset_sales_var.set(True)
                self.reset_products_var.set(True)
                self.reset_customers_var.set(True)
                self.reset_users_var.set(True)
            else:
                self.reset_sales_var.set(False)
                self.reset_products_var.set(False)
                self.reset_customers_var.set(False)
                self.reset_users_var.set(False)
        
        tk.Checkbutton(
            complete_inner,
            text="⚠ Complete Reset (All Above)",
            variable=self.reset_complete_var,
            font=('Arial', 9, 'bold'),
            bg='#FFEBEE',
            fg='#C62828',
            activebackground='#FFEBEE',
            command=toggle_complete_reset
        ).pack(anchor='w')
        
        tk.Label(
            complete_inner,
            text="Factory reset with default data",
            font=('Arial', 7),
            fg='#C62828',
            bg='#FFEBEE'
        ).pack(anchor='w', padx=20)
        
        # Compact buttons
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(fill='x')
        
        def execute_reset():
            # Check if at least one option is selected
            if not any([
                self.reset_sales_var.get(),
                self.reset_products_var.get(),
                self.reset_customers_var.get(),
                self.reset_users_var.get()
            ]):
                messagebox.showwarning(
                    "No Selection",
                    "Please select at least one option.",
                    parent=dialog
                )
                return
            
            # Build confirmation message
            actions = []
            if self.reset_sales_var.get():
                actions.append("• Sales records")
            if self.reset_products_var.get():
                actions.append("• Products")
            if self.reset_customers_var.get():
                actions.append("• Customers & ledgers")
            if self.reset_users_var.get():
                actions.append("• Users")
            
            confirm_msg = (
                "Delete the following?\n\n" +
                "\n".join(actions) +
                "\n\nThis cannot be undone."
            )
            
            # Final confirmation
            if not messagebox.askyesno(
                "Confirm Reset",
                confirm_msg,
                icon='warning',
                parent=dialog
            ):
                return
            
            dialog.destroy()
            self.perform_selective_reset(
                reset_sales=self.reset_sales_var.get(),
                reset_products=self.reset_products_var.get(),
                reset_customers=self.reset_customers_var.get(),
                reset_users=self.reset_users_var.get()
            )
        
        tk.Button(
            button_frame,
            text="Execute Reset",
            command=execute_reset,
            bg='#D32F2F',
            fg='white',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief='flat',
            cursor='hand2'
        ).pack(side='right', padx=(5, 0))
        
        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            bg='#E0E0E0',
            fg='#333333',
            font=('Arial', 9),
            padx=15,
            pady=6,
            relief='flat',
            cursor='hand2'
        ).pack(side='right', padx=5)
        
        # Compact size and center dialog
        dialog.update_idletasks()
        width = 380
        height = dialog.winfo_reqheight()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
    
    def perform_selective_reset(self, reset_sales=False, reset_products=False, 
                                reset_customers=False, reset_users=False):
        """Perform selective system reset based on user choices."""
        import os
        import sys
        from tkinter import messagebox
        
        try:
            self.logger.warning(f"Selective system reset initiated: sales={reset_sales}, "
                              f"products={reset_products}, customers={reset_customers}, users={reset_users}")
            
            # Determine if complete reset is needed
            complete_reset = all([reset_sales, reset_products, reset_customers, reset_users])
            
            if complete_reset:
                # Complete reset - delete and reinitialize database
                self.db_manager.close_connection()
                
                if os.path.exists(self.db_manager.db_path):
                    os.remove(self.db_manager.db_path)
                    self.logger.info("Database file deleted for complete reset")
                
                self.db_manager.initialize_database()
                self.logger.info("Database schema reinitialized")
                
                from src.database.init_data import initialize_database_data
                initialize_database_data(self.db_manager)
                self.logger.info("Default data loaded")
                
                messagebox.showinfo(
                    "Complete Reset Successful",
                    "System has been completely reset!\n\n"
                    "Default credentials:\n"
                    "• Admin: username=admin, password=admin123\n"
                    "• Cashier: username=cashier, password=cashier123\n\n"
                    "The application will now restart."
                )
                
                # Restart application
                python = sys.executable
                os.execl(python, python, *sys.argv)
            
            else:
                # Selective reset - delete specific tables in correct order to respect foreign keys
                # Order matters: payment_ledger -> sale_items -> sales -> customers
                
                # Step 1: Delete payment_ledger first (if resetting customers or sales)
                if reset_customers or reset_sales:
                    self.db_manager.execute_command("DELETE FROM payment_ledger", auto_commit=False)
                    self.logger.info("Payment ledger deleted")
                
                # Step 2: Delete sale_items (if resetting sales)
                if reset_sales:
                    self.db_manager.execute_command("DELETE FROM sale_items", auto_commit=False)
                    self.logger.info("Sale items deleted")
                
                # Step 3: Delete sales (if resetting sales)
                if reset_sales:
                    self.db_manager.execute_command("DELETE FROM sales", auto_commit=False)
                    self.logger.info("Sales deleted")
                
                # Step 4: Delete customers (if resetting customers)
                if reset_customers:
                    self.db_manager.execute_command("DELETE FROM customers", auto_commit=False)
                    self.logger.info("Customers deleted")
                
                # Step 5: Delete and reload products (if resetting products)
                if reset_products:
                    self.db_manager.execute_command("DELETE FROM products", auto_commit=False)
                    self.logger.info("Products deleted")
                    
                    # Reload sample products
                    from src.database.init_data import create_sample_products
                    from src.database.product_repository import ProductRepository
                    product_repo = ProductRepository(self.db_manager)
                    create_sample_products(product_repo)
                    self.logger.info("Sample products reloaded")
                
                # Step 6: Delete and recreate users (if resetting users)
                if reset_users:
                    self.db_manager.execute_command("DELETE FROM users", auto_commit=False)
                    self.logger.info("Users deleted")
                    
                    # Recreate default users
                    from src.database.init_data import create_default_users
                    from src.database.user_repository import UserRepository
                    from src.services.authentication_service import AuthenticationService
                    user_repo = UserRepository(self.db_manager)
                    auth_service = AuthenticationService(user_repo)
                    create_default_users(user_repo, auth_service)
                    self.logger.info("Default users recreated")
                
                # Commit all changes
                self.db_manager.get_connection().commit()
                
                # Build success message
                reset_items = []
                if reset_sales:
                    reset_items.append("• Sales records")
                if reset_products:
                    reset_items.append("• Products (reloaded with samples)")
                if reset_customers:
                    reset_items.append("• Customers and credit ledgers")
                if reset_users:
                    reset_items.append("• Users (reset to defaults)")
                
                success_msg = "Reset completed successfully!\n\nThe following were reset:\n" + "\n".join(reset_items)
                
                if reset_users:
                    success_msg += "\n\nDefault credentials:\n• Admin: username=admin, password=admin123\n• Cashier: username=cashier, password=cashier123"
                
                success_msg += "\n\nThe application will now restart."
                
                messagebox.showinfo("Reset Successful", success_msg)
                
                # Restart application
                python = sys.executable
                os.execl(python, python, *sys.argv)
        
        except Exception as e:
            self.logger.error(f"Failed to perform selective reset: {e}")
            messagebox.showerror(
                "Reset Failed",
                f"Failed to reset system:\n{str(e)}\n\n"
                "Please check the logs and try again."
            )

