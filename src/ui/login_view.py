"""Login view for the POS system."""
import tkinter as tk
from tkinter import messagebox
import logging

from src.services.authentication_service import AuthenticationService
from src.database.user_repository import UserRepository
from src.logging_config import get_logger


class LoginView:
    """Login screen for user authentication."""
    
    def __init__(self, root, db_manager, config, role_type=None, on_logout=None):
        """Initialize the login view.
        
        Args:
            root: Tkinter root window
            db_manager: Database manager instance
            config: Application configuration
            role_type: Optional role filter ('admin' or 'cashier')
            on_logout: Optional callback for logout action
        """
        self.root = root
        self.db_manager = db_manager
        self.config = config
        self.role_type = role_type
        self.on_logout = on_logout
        
        # Create user repository and authentication service
        user_repository = UserRepository(db_manager)
        self.auth_service = AuthenticationService(user_repository)
        self.logger = get_logger(__name__)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the login UI components."""
        # Main frame with dark background
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(expand=True, fill='both')
        
        # Back button at top-left (if callback is provided)
        if self.on_logout:
            back_btn = tk.Button(
                main_frame,
                text="← Back",
                command=self.handle_back,
                bg='#1a1a2e',
                fg='#FFC107',
                font=('Segoe UI', 10, 'bold'),
                padx=15,
                pady=8,
                relief='flat',
                bd=0,
                cursor='hand2',
                activebackground='#1a1a2e',
                activeforeground='#FFD54F'
            )
            back_btn.place(x=20, y=20)
        
        # Login card container
        card_frame = tk.Frame(
            main_frame,
            bg='#16213e',
            relief='flat',
            bd=0,
            highlightthickness=2,
            highlightbackground='#0f3460',
            highlightcolor='#0f3460'
        )
        card_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Inner padding frame
        inner_frame = tk.Frame(card_frame, bg='#16213e', padx=50, pady=40)
        inner_frame.pack()
        
        # Title
        role_title = f"{self.role_type.title()} " if self.role_type else ""
        title_label = tk.Label(
            inner_frame,
            text=f"{role_title}Login",
            font=('Segoe UI', 24, 'bold'),
            bg='#16213e',
            fg='#ffffff'
        )
        title_label.pack(pady=(0, 5))
        
        # Subtitle
        if self.role_type:
            subtitle_label = tk.Label(
                inner_frame,
                text=self.config.app_title,
                font=('Segoe UI', 11),
                bg='#16213e',
                fg='#a0a0a0'
            )
            subtitle_label.pack(pady=(0, 35))
        
        # Username field
        username_label = tk.Label(
            inner_frame,
            text="Username",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#e0e0e0',
            anchor='w'
        )
        username_label.pack(fill='x', pady=(0, 5))
        
        self.username_entry = tk.Entry(
            inner_frame,
            width=30,
            font=('Segoe UI', 11),
            bg='#0f3460',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief='flat',
            bd=0,
            highlightthickness=1,
            highlightbackground='#533483',
            highlightcolor='#6a4c93'
        )
        self.username_entry.pack(fill='x', ipady=8, pady=(0, 20))
        
        # Password field
        password_label = tk.Label(
            inner_frame,
            text="Password",
            font=('Segoe UI', 10, 'bold'),
            bg='#16213e',
            fg='#e0e0e0',
            anchor='w'
        )
        password_label.pack(fill='x', pady=(0, 5))
        
        self.password_entry = tk.Entry(
            inner_frame,
            width=30,
            font=('Segoe UI', 11),
            bg='#0f3460',
            fg='#ffffff',
            insertbackground='#ffffff',
            show='●',
            relief='flat',
            bd=0,
            highlightthickness=1,
            highlightbackground='#533483',
            highlightcolor='#6a4c93'
        )
        self.password_entry.pack(fill='x', ipady=8, pady=(0, 30))
        
        # Login button
        login_button = tk.Button(
            inner_frame,
            text="Login",
            command=self.handle_login,
            bg='#1976d2',
            fg='white',
            font=('Segoe UI', 12, 'bold'),
            width=25,
            height=2,
            cursor='hand2',
            relief='flat',
            bd=0,
            activebackground='#2196f3',
            activeforeground='white'
        )
        login_button.pack(pady=(0, 20))
        
        # Info label
        if self.role_type:
            info_text = f"Default {self.role_type} credentials:\n"
            if self.role_type == 'admin':
                info_text += "admin / admin123"
            else:
                info_text += "cashier / cashier123"
        else:
            info_text = "Default credentials:\nAdmin: admin/admin123\nCashier: cashier/cashier123"
        
        info_label = tk.Label(
            inner_frame,
            text=info_text,
            font=('Segoe UI', 8),
            bg='#16213e',
            fg='#666666',
            justify='center'
        )
        info_label.pack(pady=(10, 0))
        
        # Bind Enter key to login
        self.username_entry.bind('<Return>', lambda e: self.handle_login())
        self.password_entry.bind('<Return>', lambda e: self.handle_login())
        
        # Focus on username field
        self.username_entry.focus()
    
    def handle_login(self):
        """Handle login button click."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        # Validate input
        if not username:
            messagebox.showerror("Login Error", "Please enter a username")
            self.username_entry.focus()
            return
        
        if not password:
            messagebox.showerror("Login Error", "Please enter a password")
            self.password_entry.focus()
            return
        
        try:
            # Attempt login
            self.logger.info(f"Login attempt for user: {username}")
            session = self.auth_service.login(username, password)
            
            # Check if role matches (if role filter is set)
            if self.role_type and session.user.role != self.role_type:
                self.logger.warning(f"Role mismatch: expected {self.role_type}, got {session.user.role}")
                messagebox.showerror(
                    "Login Failed",
                    f"This login is for {self.role_type} users only.\n\n"
                    "Please use the correct credentials."
                )
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus()
                return
            
            self.logger.info(f"Login successful for user: {username} (role: {session.user.role})")
            
            # Check if password change is required
            if session.user.force_password_change:
                self.logger.info(f"User {username} must change password")
                self.show_force_password_change(session)
                return
            
            # Navigate to appropriate dashboard based on role
            if session.user.role == 'admin':
                self.show_admin_dashboard(session)
            else:
                self.show_cashier_dashboard(session)
        
        except Exception as e:
            self.logger.warning(f"Login failed for user: {username} - {e}")
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password.\n\n"
                "Please try again."
            )
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus()
    
    def show_admin_dashboard(self, session):
        """Show admin dashboard.
        
        Args:
            session: User session
        """
        from src.ui.admin_dashboard_view import AdminDashboardView
        
        # Clear login screen
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Resize window for dashboard
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        
        # Show admin dashboard with logout callback
        AdminDashboardView(self.root, self.db_manager, self.config, session, self.on_logout)
        self.logger.info("Admin dashboard loaded")
    
    def show_cashier_dashboard(self, session):
        """Show cashier dashboard.
        
        Args:
            session: User session
        """
        from src.ui.cashier_dashboard_view import CashierDashboardView
        
        # Clear login screen
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Resize window for dashboard
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        
        # Show cashier dashboard with logout callback
        CashierDashboardView(self.root, self.db_manager, self.config, session, self.on_logout)
        self.logger.info("Cashier dashboard loaded")
    
    def handle_back(self):
        """Handle back button to return to main menu."""
        if self.on_logout:
            self.on_logout()
    
    def show_force_password_change(self, session):
        """Show forced password change dialog."""
        from src.services.user_management_service import UserManagementService
        from src.database.user_repository import UserRepository
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Password Change Required")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.protocol("WM_DELETE_WINDOW", lambda: None)  # Prevent closing
        
        # Message frame
        msg_frame = tk.Frame(dialog, padx=30, pady=20, bg='#FFF3CD')
        msg_frame.pack(fill='x')
        
        tk.Label(
            msg_frame,
            text="⚠️ Password Change Required",
            font=('Arial', 14, 'bold'),
            bg='#FFF3CD',
            fg='#856404'
        ).pack()
        
        tk.Label(
            msg_frame,
            text="You must change your password before continuing.",
            font=('Arial', 10),
            bg='#FFF3CD',
            fg='#856404'
        ).pack(pady=(5, 0))
        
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
                # Create user management service
                user_repo = UserRepository(self.db_manager)
                user_mgmt_service = UserManagementService(user_repo, self.auth_service)
                
                # Change password
                user_mgmt_service.change_password(session.user, current_pwd, new_pwd)
                
                self.logger.info(f"Password changed successfully for user {session.user.username}")
                
                messagebox.showinfo(
                    "Password Changed",
                    "Your password has been changed successfully!\n\n"
                    "You will now be redirected to your dashboard."
                )
                
                dialog.destroy()
                
                # Navigate to appropriate dashboard
                if session.user.role == 'admin':
                    self.show_admin_dashboard(session)
                else:
                    self.show_cashier_dashboard(session)
            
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
        change_btn.pack()
        
        # Auto-size dialog
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(width, height)
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
