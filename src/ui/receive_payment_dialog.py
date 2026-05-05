"""Dialog for receiving customer payments"""
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
from typing import Optional, List
from src.services.customer_service import CustomerService
from src.models.customer import Customer
from src.models.sale import Sale
from src.exceptions import ValidationError, BusinessLogicError


class ReceivePaymentDialog(tk.Toplevel):
    """Dialog for recording customer payments"""
    
    def __init__(self, parent, customer_service: CustomerService, customer: Customer, 
                 cashier_id: int, credit_sales: Optional[List[Sale]] = None):
        """Initialize the receive payment dialog.
        
        Args:
            parent: Parent window
            customer_service: CustomerService instance for processing payments
            customer: Customer making the payment
            cashier_id: ID of the cashier receiving the payment
            credit_sales: Optional list of customer's credit sales for linking
        """
        super().__init__(parent)
        self.customer_service = customer_service
        self.customer = customer
        self.cashier_id = cashier_id
        self.credit_sales = credit_sales or []
        self.result = None
        
        self.title("Receive Payment")
        self.geometry("450x400")
        self.resizable(False, False)
        
        # Center the dialog
        self.transient(parent)
        self.grab_set()
        
        self.setup_ui()
        
        # Focus on amount field
        self.amount_entry.focus()
    
    def setup_ui(self):
        """Setup the dialog UI"""
        # Main frame
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="Receive Payment",
            font=('Arial', 14, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Customer name (read-only)
        name_label = tk.Label(main_frame, text="Customer:", font=('Arial', 10, 'bold'))
        name_label.grid(row=1, column=0, sticky='e', padx=(0, 10), pady=5)
        
        name_value = tk.Label(
            main_frame,
            text=self.customer.name,
            font=('Arial', 10)
        )
        name_value.grid(row=1, column=1, sticky='w', pady=5)
        
        # Current balance (read-only)
        balance_label = tk.Label(main_frame, text="Current Balance:", font=('Arial', 10, 'bold'))
        balance_label.grid(row=2, column=0, sticky='e', padx=(0, 10), pady=5)
        
        balance_value = tk.Label(
            main_frame,
            text=f"Rs {self.customer.total_balance_due:.2f}",
            font=('Arial', 10),
            fg='red' if self.customer.total_balance_due > 0 else 'green'
        )
        balance_value.grid(row=2, column=1, sticky='w', pady=5)
        
        # Amount input field
        amount_label = tk.Label(main_frame, text="Amount: *", font=('Arial', 10))
        amount_label.grid(row=3, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.amount_entry = tk.Entry(main_frame, width=30, font=('Arial', 10))
        self.amount_entry.grid(row=3, column=1, sticky='w', pady=5)
        
        # Sale selection dropdown (optional)
        sale_label = tk.Label(main_frame, text="Link to Sale:", font=('Arial', 10))
        sale_label.grid(row=4, column=0, sticky='e', padx=(0, 10), pady=5)
        
        # Prepare sale options
        sale_options = ["None (General Payment)"]
        self.sale_id_map = {0: None}
        
        for idx, sale in enumerate(self.credit_sales, start=1):
            sale_text = f"Bill #{sale.bill_number} - Rs {sale.amount_due:.2f} due"
            sale_options.append(sale_text)
            self.sale_id_map[idx] = sale.sale_id
        
        self.sale_var = tk.StringVar(value=sale_options[0])
        sale_dropdown = ttk.Combobox(
            main_frame,
            textvariable=self.sale_var,
            values=sale_options,
            state='readonly',
            width=27,
            font=('Arial', 10)
        )
        sale_dropdown.grid(row=4, column=1, sticky='w', pady=5)
        
        # Notes text area
        notes_label = tk.Label(main_frame, text="Notes:", font=('Arial', 10))
        notes_label.grid(row=5, column=0, sticky='ne', padx=(0, 10), pady=5)
        
        self.notes_text = tk.Text(main_frame, width=30, height=4, font=('Arial', 10))
        self.notes_text.grid(row=5, column=1, sticky='w', pady=5)
        
        # Required fields note
        note_label = tk.Label(
            main_frame,
            text="* Required fields",
            font=('Arial', 8),
            fg='gray'
        )
        note_label.grid(row=6, column=0, columnspan=2, pady=(10, 0))
        
        # Buttons frame
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=(20, 0))
        
        # Confirm button
        confirm_btn = tk.Button(
            button_frame,
            text="Confirm",
            command=self.process_payment,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=10,
            cursor='hand2'
        )
        confirm_btn.pack(side='left', padx=5)
        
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
        
        # Bind Enter key to confirm
        self.bind('<Return>', lambda e: self.process_payment())
        self.bind('<Escape>', lambda e: self.destroy())
    
    def validate_amount(self) -> Optional[Decimal]:
        """Validate the payment amount.
        
        Returns:
            Decimal amount if valid, None otherwise
        """
        amount_str = self.amount_entry.get().strip()
        
        if not amount_str:
            messagebox.showerror(
                "Validation Error",
                "Payment amount is required.",
                parent=self
            )
            self.amount_entry.focus()
            return None
        
        try:
            amount = Decimal(amount_str)
        except (InvalidOperation, ValueError):
            messagebox.showerror(
                "Validation Error",
                "Invalid amount. Please enter a valid number.",
                parent=self
            )
            self.amount_entry.focus()
            return None
        
        if amount <= 0:
            messagebox.showerror(
                "Validation Error",
                "Payment amount must be greater than zero.",
                parent=self
            )
            self.amount_entry.focus()
            return None
        
        if amount > self.customer.total_balance_due:
            messagebox.showerror(
                "Validation Error",
                f"Payment amount (Rs {amount:.2f}) cannot exceed customer balance (Rs {self.customer.total_balance_due:.2f}).",
                parent=self
            )
            self.amount_entry.focus()
            return None
        
        return amount
    
    def process_payment(self):
        """Process the payment"""
        amount = self.validate_amount()
        if amount is None:
            return
        
        # Get selected sale ID
        selected_sale_idx = self.sale_var.get()
        sale_id = None
        for idx, option in enumerate(["None (General Payment)"] + 
                                     [f"Bill #{s.bill_number} - Rs {s.amount_due:.2f} due" 
                                      for s in self.credit_sales]):
            if option == selected_sale_idx:
                sale_id = self.sale_id_map.get(idx)
                break
        
        # Get notes
        notes = self.notes_text.get("1.0", tk.END).strip()
        
        try:
            # Process payment using service
            payment = self.customer_service.receive_payment(
                customer_id=self.customer.customer_id,
                amount=amount,
                cashier_id=self.cashier_id,
                sale_id=sale_id,
                notes=notes
            )
            self.result = payment
            
            messagebox.showinfo(
                "Success",
                f"Payment of Rs {amount:.2f} received successfully!\n"
                f"New balance: Rs {self.customer.total_balance_due - amount:.2f}",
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
                f"Failed to process payment: {str(e)}",
                parent=self
            )
