"""User Management view for admin operations."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import logging

from src.services.user_management_service import UserManagementService
from src.models.session import Session
from src.logging_config import get_logger


class UserManagementView:
    """User management interface for administrators."""
    
    def __init__(self, root, db_manager, config, session, user_management_service):
        """
        Initialize the User Management view.
        
        Args:
            root: Tkinter root window
            db_manager: Database manager instance
            config: Application configuration
            session: Current admin session
            user_management_service: UserManagementService instance
        """
        self.root = root
        self.db_manager = db_manager
        self.config = config
        self.session = session
        self.user_management_service = user_management_service
        self.logger = get_logger(__name__)
        
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        """Setup the user management UI."""
        # Main container
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill='both', expand=True)
        
        # Header
        header_frame = tk.Frame(main_frame, bg='#2196F3', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="User Management",
            font=('Arial', 16, 'bold'),
            bg='#2196F3',
            fg='white'
        )
        title_label.pack(side='left', padx=20, pady=15)
        
        # Content area
        content_frame = tk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Users list
        list_frame = tk.LabelFrame(content_frame, text="System Users", font=('Arial', 11, 'bold'))
        list_frame.pack(fill='both', expand=True)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview for users
        columns = ('ID', 'Username', 'Role', 'Force Change', 'Created')
        self.users_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=15
        )
        scrollbar.config(command=self.users_tree.yview)
        
        # Configure columns
        self.users_tree.heading('ID', text='ID')
        self.users_tree.heading('Username', text='Username')
        self.users_tree.heading('Role', text='Role')
        self.users_tree.heading('Force Change', text='Must Change Password')
        self.users_tree.heading('Created', text='Created Date')
        
        self.users_tree.column('ID', width=50, anchor='center')
        self.users_tree.column('Username', width=150)
        self.users_tree.column('Role', width=100, anchor='center')
        self.users_tree.column('Force Change', width=150, anchor='center')
        self.users_tree.column('Created', width=150, anchor='center')
        
        self.users_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Action buttons
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill='x', pady=(10, 0))
        
        reset_pwd_btn = tk.Button(
            button_frame,
            text="🔑 Reset Password",
            command=self.handle_reset_password,
            bg='#FF9800',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        )
        reset_pwd_btn.pack(side='left', padx=5)
        
        create_user_btn = tk.Button(
            button_frame,
            text="➕ Create User",
            command=self.handle_create_user,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        )
        create_user_btn.pack(side='left', padx=5)
        
        delete_user_btn = tk.Button(
            button_frame,
            text="🗑 Delete User",
            command=self.handle_delete_user,
            bg='#f44336',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=8
        )
        delete_user_btn.pack(side='left', padx=5)
        
        refresh_btn = tk.Button(
            button_frame,
            text="🔄 Refresh",
            command=self.load_users,
            bg='#2196F3',
            fg='white',
            font=('Arial', 10),
            padx=15,
            pady=8
        )
        refresh_btn.pack(side='left', padx=5)
        
        close_btn = tk.Button(
            button_frame,
            text="Close",
            command=self.root.destroy,
            bg='#757575',
            fg='white',
            font=('Arial', 10),
            padx=15,
            pady=8
        )
        close_btn.pack(side='right', padx=5)
    
    def load_users(self):
        """Load and display all users."""
        # Clear current list
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        try:
            users = self.user_management_service.list_all_users()
            
            for user in users:
                force_change = "Yes" if user.force_password_change else "No"
                created_date = user.created_at.strftime("%Y-%m-%d %H:%M")
                
                self.users_tree.insert('', 'end', values=(
                    user.user_id,
                    user.username,
                    user.role.capitalize(),
                    force_change,
                    created_date
                ))
        
        except Exception as e:
            self.logger.error(f"Failed to load users: {e}")
            messagebox.showerror("Error", f"Failed to load users: {e}")
    
    def handle_reset_password(self):
        """Handle password reset for selected user."""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a user to reset password")
            return
        
        # Get user ID from selection
        item = self.users_tree.item(selection[0])
        user_id = int(item['values'][0])
        username = item['values'][1]
        
        # Confirm action
        confirm = messagebox.askyesno(
            "Confirm Password Reset",
            f"Reset password for user '{username}'?\n\n"
            "A temporary password will be generated.\n"
            "The user will be forced to change it on next login."
        )
        
        if not confirm:
            return
        
        # Ask for new temporary password
        new_password = simpledialog.askstring(
            "New Temporary Password",
            f"Enter temporary password for '{username}':\n\n"
            "(Minimum 4 characters)",
            show='*'
        )
        
        if not new_password:
            return
        
        try:
            # Reset password
            self.user_management_service.reset_user_password(
                user_id,
                new_password,
                self.session.user
            )
            
            self.logger.info(f"Password reset for user {username} by {self.session.user.username}")
            
            messagebox.showinfo(
                "Password Reset Successful",
                f"Password reset for '{username}'.\n\n"
                f"Temporary password: {new_password}\n\n"
                "IMPORTANT:\n"
                "- Give this password to the user securely\n"
                "- User will be forced to change it on next login\n"
                "- Write it down or save it securely"
            )
            
            # Reload users
            self.load_users()
        
        except Exception as e:
            self.logger.error(f"Failed to reset password: {e}")
            messagebox.showerror("Reset Failed", f"Failed to reset password: {e}")
    
    def handle_create_user(self):
        """Handle creating a new user."""
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Create New User")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Form
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack()
        
        tk.Label(form_frame, text="Username:", font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5)
        username_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        username_entry.grid(row=0, column=1, pady=5)
        username_entry.focus()
        
        tk.Label(form_frame, text="Password:", font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5)
        password_entry = tk.Entry(form_frame, width=30, font=('Arial', 10), show='*')
        password_entry.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Role:", font=('Arial', 10)).grid(row=2, column=0, sticky='w', pady=5)
        role_var = tk.StringVar(value="cashier")
        role_frame = tk.Frame(form_frame)
        role_frame.grid(row=2, column=1, sticky='w', pady=5)
        tk.Radiobutton(role_frame, text="Cashier", variable=role_var, value="cashier").pack(side='left', padx=5)
        tk.Radiobutton(role_frame, text="Admin", variable=role_var, value="admin").pack(side='left', padx=5)
        
        def create_user():
            username = username_entry.get().strip()
            password = password_entry.get()
            role = role_var.get()
            
            if not username:
                messagebox.showerror("Error", "Username cannot be empty")
                return
            
            if not password:
                messagebox.showerror("Error", "Password cannot be empty")
                return
            
            try:
                self.user_management_service.create_user(
                    username,
                    password,
                    role,
                    self.session.user
                )
                
                self.logger.info(f"User {username} created by {self.session.user.username}")
                
                messagebox.showinfo(
                    "User Created",
                    f"User '{username}' created successfully!\n\n"
                    f"Username: {username}\n"
                    f"Password: {password}\n"
                    f"Role: {role.capitalize()}\n\n"
                    "User will be forced to change password on first login."
                )
                
                dialog.destroy()
                self.load_users()
            
            except Exception as e:
                self.logger.error(f"Failed to create user: {e}")
                messagebox.showerror("Create Failed", f"Failed to create user: {e}")
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        create_btn = tk.Button(
            btn_frame,
            text="Create",
            command=create_user,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        create_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            bg='#757575',
            fg='white',
            font=('Arial', 10),
            padx=20,
            pady=5
        )
        cancel_btn.pack(side='left', padx=5)
        
        # Auto-size dialog
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(width, height)
    
    def handle_delete_user(self):
        """Handle deleting a user."""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a user to delete")
            return
        
        # Get user info from selection
        item = self.users_tree.item(selection[0])
        user_id = int(item['values'][0])
        username = item['values'][1]
        
        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete user '{username}'?\n\n"
            "This action cannot be undone!"
        )
        
        if not confirm:
            return
        
        try:
            self.user_management_service.delete_user(user_id, self.session.user)
            
            self.logger.info(f"User {username} deleted by {self.session.user.username}")
            
            messagebox.showinfo("User Deleted", f"User '{username}' has been deleted.")
            
            # Reload users
            self.load_users()
        
        except Exception as e:
            self.logger.error(f"Failed to delete user: {e}")
            messagebox.showerror("Delete Failed", f"Failed to delete user: {e}")
