"""Dialog for adding new customers"""
import tkinter as tk
from tkinter import ttk, messagebox
from src.services.customer_service import CustomerService
from src.exceptions import ValidationError, BusinessLogicError


class AddCustomerDialog(tk.Toplevel):
    """Dialog for registering new customers"""
    
    def __init__(self, parent, customer_service: CustomerService):
        """Initialize the add customer dialog.
        
        Args:
            parent: Parent window
            customer_service: CustomerService instance for creating customers
        """
        super().__init__(parent)
        self.customer_service = customer_service
        self.result = None
        
        self.title("Add New Customer")
        self.geometry("400x250")
        self.resizable(False, False)
        
        # Center the dialog
        self.transient(parent)
        self.grab_set()
        
        self.setup_ui()
        
        # Focus on name field
        self.name_entry.focus()
    
    def setup_ui(self):
        """Setup the dialog UI"""
        # Main frame
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="Register New Customer",
            font=('Arial', 14, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Name field (required)
        name_label = tk.Label(main_frame, text="Name: *", font=('Arial', 10))
        name_label.grid(row=1, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.name_entry = tk.Entry(main_frame, width=30, font=('Arial', 10))
        self.name_entry.grid(row=1, column=1, sticky='w', pady=5)
        
        # Phone field (required)
        phone_label = tk.Label(main_frame, text="Phone: *", font=('Arial', 10))
        phone_label.grid(row=2, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.phone_entry = tk.Entry(main_frame, width=30, font=('Arial', 10))
        self.phone_entry.grid(row=2, column=1, sticky='w', pady=5)
        
        # Email field (optional)
        email_label = tk.Label(main_frame, text="Email:", font=('Arial', 10))
        email_label.grid(row=3, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.email_entry = tk.Entry(main_frame, width=30, font=('Arial', 10))
        self.email_entry.grid(row=3, column=1, sticky='w', pady=5)
        
        # Required fields note
        note_label = tk.Label(
            main_frame,
            text="* Required fields",
            font=('Arial', 8),
            fg='gray'
        )
        note_label.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        
        # Buttons frame
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=(20, 0))
        
        # Save button
        save_btn = tk.Button(
            button_frame,
            text="Save",
            command=self.save_customer,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=10,
            cursor='hand2'
        )
        save_btn.pack(side='left', padx=5)
        
        # Cancel button
        cancel_btn = tk.Button(
            button_frame,
            text="Cancel",
            command=self.destroy,
            bg='#f44336',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=10,
            cursor='hand2'
        )
        cancel_btn.pack(side='left', padx=5)
        
        # Bind Enter key to save
        self.bind('<Return>', lambda e: self.save_customer())
        self.bind('<Escape>', lambda e: self.destroy())
    
    def validate_inputs(self) -> bool:
        """Validate input fields.
        
        Returns:
            True if all inputs are valid, False otherwise
        """
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        if not name:
            messagebox.showerror(
                "Validation Error",
                "Customer name is required.",
                parent=self
            )
            self.name_entry.focus()
            return False
        
        if not phone:
            messagebox.showerror(
                "Validation Error",
                "Phone number is required.",
                parent=self
            )
            self.phone_entry.focus()
            return False
        
        return True
    
    def save_customer(self):
        """Save the new customer"""
        if not self.validate_inputs():
            return
        
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        
        try:
            # Create customer using service
            customer = self.customer_service.create_customer(name, phone, email)
            self.result = customer
            
            messagebox.showinfo(
                "Success",
                f"Customer '{name}' registered successfully!",
                parent=self
            )
            self.destroy()
            
        except ValidationError as e:
            messagebox.showerror(
                "Validation Error",
                f"{e.field}: {e.message}",
                parent=self
            )
        except BusinessLogicError as e:
            messagebox.showerror(
                "Error",
                str(e),
                parent=self
            )
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Failed to create customer: {str(e)}",
                parent=self
            )
