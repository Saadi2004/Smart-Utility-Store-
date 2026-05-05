"""Customer Ledger View for managing customer credit and payments"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List
from datetime import datetime
from src.services.customer_service import CustomerService
from src.models.customer import Customer
from src.models.sale import Sale
from src.models.payment_ledger import PaymentLedgerEntry
from src.ui.receive_payment_dialog import ReceivePaymentDialog


class CustomerLedgerView(tk.Frame):
    """Main dashboard for customer credit management"""
    
    def __init__(self, parent, customer_service: CustomerService, cashier_id: int, 
                 on_back=None):
        """Initialize the customer ledger view.
        
        Args:
            parent: Parent widget
            customer_service: CustomerService instance
            cashier_id: ID of the current user (cashier/admin)
            on_back: Callback function when back button is clicked
        """
        super().__init__(parent)
        self.customer_service = customer_service
        self.cashier_id = cashier_id
        self.on_back = on_back
        
        self.selected_customer: Optional[Customer] = None
        self.credit_sales: List[Sale] = []
        self.payment_history: List[PaymentLedgerEntry] = []
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the customer ledger UI"""
        # Header
        self.create_header()
        
        # Main content area
        content_frame = tk.Frame(self)
        content_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left panel - Customer search and list
        left_panel = tk.Frame(content_frame, relief='ridge', borderwidth=2)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.create_customer_search_section(left_panel)
        
        # Right panel - Customer details
        right_panel = tk.Frame(content_frame, relief='ridge', borderwidth=2)
        right_panel.pack(side='right', fill='both', expand=True, padx=(5, 0))
        self.create_customer_details_section(right_panel)
    
    def create_header(self):
        """Create header with title and back button"""
        header_frame = tk.Frame(self, bg='#2196F3', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="Customer Ledger",
            font=('Arial', 16, 'bold'),
            bg='#2196F3',
            fg='white'
        )
        title_label.pack(side='left', padx=20, pady=15)
        
        # Back button
        if self.on_back:
            back_btn = tk.Button(
                header_frame,
                text="← Back",
                command=self.on_back,
                bg='white',
                fg='#2196F3',
                font=('Arial', 10, 'bold'),
                cursor='hand2',
                relief='flat',
                padx=15,
                pady=5
            )
            back_btn.pack(side='right', padx=20, pady=15)
    
    def create_customer_search_section(self, parent):
        """Create customer search and list section"""
        # Search frame
        search_frame = tk.Frame(parent, bg='#f5f5f5')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        search_label = tk.Label(
            search_frame,
            text="Search Customer:",
            font=('Arial', 10, 'bold'),
            bg='#f5f5f5'
        )
        search_label.pack(side='left', padx=(0, 10))
        
        self.search_entry = tk.Entry(search_frame, width=25, font=('Arial', 10))
        self.search_entry.pack(side='left', padx=(0, 10))
        self.search_entry.bind('<Return>', lambda e: self.search_customers())
        
        search_btn = tk.Button(
            search_frame,
            text="Search",
            command=self.search_customers,
            bg='#2196F3',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2'
        )
        search_btn.pack(side='left')
        
        # Customer list
        list_label = tk.Label(
            parent,
            text="Customers",
            font=('Arial', 11, 'bold')
        )
        list_label.pack(padx=10, pady=(10, 5))
        
        # Treeview for customer list
        list_frame = tk.Frame(parent)
        list_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Customer list treeview
        self.customer_tree = ttk.Treeview(
            list_frame,
            columns=('name', 'phone', 'balance'),
            show='headings',
            yscrollcommand=scrollbar.set,
            selectmode='browse'
        )
        
        self.customer_tree.heading('name', text='Name')
        self.customer_tree.heading('phone', text='Phone')
        self.customer_tree.heading('balance', text='Balance (Rs)')
        
        self.customer_tree.column('name', width=150)
        self.customer_tree.column('phone', width=100)
        self.customer_tree.column('balance', width=100, anchor='e')
        
        self.customer_tree.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.customer_tree.yview)
        
        # Bind selection event
        self.customer_tree.bind('<<TreeviewSelect>>', self.on_customer_selected)
        
        # Load all customers initially
        self.load_all_customers()
    
    def create_customer_details_section(self, parent):
        """Create customer details section"""
        # Details header
        details_header = tk.Frame(parent, bg='#f5f5f5')
        details_header.pack(fill='x', padx=10, pady=10)
        
        details_label = tk.Label(
            details_header,
            text="Customer Details",
            font=('Arial', 11, 'bold'),
            bg='#f5f5f5'
        )
        details_label.pack(side='left')
        
        # Customer info frame
        info_frame = tk.LabelFrame(parent, text="Information", font=('Arial', 10, 'bold'))
        info_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        # Name
        self.name_label = tk.Label(info_frame, text="Name: -", font=('Arial', 10))
        self.name_label.pack(anchor='w', padx=10, pady=2)
        
        # Phone
        self.phone_label = tk.Label(info_frame, text="Phone: -", font=('Arial', 10))
        self.phone_label.pack(anchor='w', padx=10, pady=2)
        
        # Email
        self.email_label = tk.Label(info_frame, text="Email: -", font=('Arial', 10))
        self.email_label.pack(anchor='w', padx=10, pady=2)
        
        # Balance
        self.balance_label = tk.Label(
            info_frame,
            text="Balance: Rs 0.00",
            font=('Arial', 10, 'bold'),
            fg='green'
        )
        self.balance_label.pack(anchor='w', padx=10, pady=2)
        
        # Receive Payment button
        self.payment_btn = tk.Button(
            info_frame,
            text="Receive Payment",
            command=self.open_receive_payment_dialog,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            state='disabled'
        )
        self.payment_btn.pack(pady=10)
        
        # Credit Sales section
        sales_frame = tk.LabelFrame(parent, text="Credit Sales", font=('Arial', 10, 'bold'))
        sales_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Sales treeview
        sales_tree_frame = tk.Frame(sales_frame)
        sales_tree_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        sales_scrollbar = ttk.Scrollbar(sales_tree_frame)
        sales_scrollbar.pack(side='right', fill='y')
        
        self.sales_tree = ttk.Treeview(
            sales_tree_frame,
            columns=('bill', 'date', 'total', 'paid', 'due', 'status'),
            show='headings',
            yscrollcommand=sales_scrollbar.set,
            height=5
        )
        
        self.sales_tree.heading('bill', text='Bill #')
        self.sales_tree.heading('date', text='Date')
        self.sales_tree.heading('total', text='Total')
        self.sales_tree.heading('paid', text='Paid')
        self.sales_tree.heading('due', text='Due')
        self.sales_tree.heading('status', text='Status')
        
        self.sales_tree.column('bill', width=80)
        self.sales_tree.column('date', width=90)
        self.sales_tree.column('total', width=70, anchor='e')
        self.sales_tree.column('paid', width=70, anchor='e')
        self.sales_tree.column('due', width=70, anchor='e')
        self.sales_tree.column('status', width=70)
        
        self.sales_tree.pack(side='left', fill='both', expand=True)
        sales_scrollbar.config(command=self.sales_tree.yview)
        
        # Bind double-click to view bill
        self.sales_tree.bind('<Double-1>', lambda e: self.show_bill_details())
        
        # Payment History section
        history_frame = tk.LabelFrame(parent, text="Payment History", font=('Arial', 10, 'bold'))
        history_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # History treeview
        history_tree_frame = tk.Frame(history_frame)
        history_tree_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        history_scrollbar = ttk.Scrollbar(history_tree_frame)
        history_scrollbar.pack(side='right', fill='y')
        
        self.history_tree = ttk.Treeview(
            history_tree_frame,
            columns=('date', 'amount', 'cashier', 'notes'),
            show='headings',
            yscrollcommand=history_scrollbar.set,
            height=5
        )
        
        self.history_tree.heading('date', text='Date')
        self.history_tree.heading('amount', text='Amount')
        self.history_tree.heading('cashier', text='Received By')
        self.history_tree.heading('notes', text='Notes')
        
        self.history_tree.column('date', width=120)
        self.history_tree.column('amount', width=80, anchor='e')
        self.history_tree.column('cashier', width=100)
        self.history_tree.column('notes', width=150)
        
        self.history_tree.pack(side='left', fill='both', expand=True)
        history_scrollbar.config(command=self.history_tree.yview)
    
    def load_all_customers(self):
        """Load all customers with outstanding balance"""
        try:
            customers = self.customer_service.get_customers_with_outstanding_balance()
            self.display_customers(customers)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load customers: {str(e)}")
    
    def search_customers(self):
        """Search customers by name or phone"""
        search_term = self.search_entry.get().strip()
        
        if not search_term:
            self.load_all_customers()
            return
        
        try:
            customers = self.customer_service.search_customers(search_term)
            self.display_customers(customers)
        except Exception as e:
            messagebox.showerror("Error", f"Search failed: {str(e)}")
    
    def display_customers(self, customers: List[Customer]):
        """Display customers in the treeview"""
        # Clear existing items
        for item in self.customer_tree.get_children():
            self.customer_tree.delete(item)
        
        # Add customers
        for customer in customers:
            self.customer_tree.insert(
                '',
                'end',
                values=(
                    customer.name,
                    customer.phone,
                    f"{customer.total_balance_due:.2f}"
                ),
                tags=(str(customer.customer_id),)
            )
    
    def on_customer_selected(self, event):
        """Handle customer selection"""
        selection = self.customer_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        customer_id = int(self.customer_tree.item(item, 'tags')[0])
        
        try:
            customer = self.customer_service.get_customer(customer_id)
            if customer:
                self.select_customer(customer)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load customer: {str(e)}")
    
    def select_customer(self, customer: Customer):
        """Load and display customer details"""
        self.selected_customer = customer
        self.show_customer_details()
        
        # Enable payment button if customer has balance
        if customer.has_outstanding_balance():
            self.payment_btn.config(state='normal')
        else:
            self.payment_btn.config(state='disabled')
    
    def show_customer_details(self):
        """Display selected customer details"""
        if not self.selected_customer:
            return
        
        customer = self.selected_customer
        
        # Update info labels
        self.name_label.config(text=f"Name: {customer.name}")
        self.phone_label.config(text=f"Phone: {customer.phone}")
        self.email_label.config(text=f"Email: {customer.email or '-'}")
        
        balance_color = 'red' if customer.total_balance_due > 0 else 'green'
        self.balance_label.config(
            text=f"Balance: Rs {customer.total_balance_due:.2f}",
            fg=balance_color
        )
        
        # Load credit sales
        try:
            self.credit_sales = self.customer_service.get_customer_credit_sales(customer.customer_id)
            self.display_credit_sales()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load credit sales: {str(e)}")
        
        # Load payment history
        try:
            self.payment_history = self.customer_service.get_customer_payment_history(customer.customer_id)
            self.display_payment_history()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load payment history: {str(e)}")
    
    def display_credit_sales(self):
        """Display credit sales in treeview"""
        # Clear existing items
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
        
        # Add sales
        for sale in self.credit_sales:
            self.sales_tree.insert(
                '',
                'end',
                values=(
                    sale.bill_number,
                    sale.sale_date.strftime('%Y-%m-%d'),
                    f"{sale.total:.2f}",
                    f"{sale.amount_paid:.2f}",
                    f"{sale.amount_due:.2f}",
                    sale.payment_status
                )
            )
    
    def display_payment_history(self):
        """Display payment history in treeview"""
        # Clear existing items
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Add payments
        for payment in self.payment_history:
            self.history_tree.insert(
                '',
                'end',
                values=(
                    payment.payment_date.strftime('%Y-%m-%d %H:%M'),
                    f"{payment.amount_paid:.2f}",
                    f"User #{payment.received_by}",
                    payment.notes or '-'
                )
            )
    
    def open_receive_payment_dialog(self):
        """Open the receive payment dialog"""
        if not self.selected_customer:
            return
        
        dialog = ReceivePaymentDialog(
            self,
            self.customer_service,
            self.selected_customer,
            self.cashier_id,
            self.credit_sales
        )
        self.wait_window(dialog)
        
        # Refresh customer data if payment was made
        if dialog.result:
            self.refresh_customer_data()
    
    def refresh_customer_data(self):
        """Refresh customer data after payment"""
        if not self.selected_customer:
            return
        
        try:
            # Reload customer
            customer = self.customer_service.get_customer(self.selected_customer.customer_id)
            if customer:
                self.select_customer(customer)
                
            # Refresh customer list
            self.search_customers()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh data: {str(e)}")

    
    def show_bill_details(self):
        """Show detailed bill information for selected credit sale"""
        selection = self.sales_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a credit sale to view bill details")
            return
        
        # Get bill number from selection
        item = self.sales_tree.item(selection[0])
        bill_number = item['values'][0]
        
        # Find the sale object
        selected_sale = None
        for sale in self.credit_sales:
            if sale.bill_number == bill_number:
                selected_sale = sale
                break
        
        if not selected_sale:
            messagebox.showerror("Error", "Sale not found")
            return
        
        # Create bill details dialog
        dialog = tk.Toplevel(self)
        dialog.title(f"Bill Details - {bill_number}")
        dialog.transient(self)
        dialog.grab_set()
        
        # Get screen dimensions for sizing
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        dialog_width = min(700, int(screen_width * 0.6))
        dialog_height = min(600, int(screen_height * 0.7))
        
        # Header
        header_frame = tk.Frame(dialog, bg='#009688', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text=f"📄 Bill Details - {bill_number}",
            font=('Arial', 14, 'bold'),
            bg='#009688',
            fg='white'
        ).pack(side='left', padx=20, pady=15)
        
        # Main content with scrollbar
        main_frame = tk.Frame(dialog)
        main_frame.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Content frame
        content_frame = tk.Frame(scrollable_frame, padx=20, pady=20)
        content_frame.pack(fill='both', expand=True)
        
        # Customer Information
        customer_frame = tk.LabelFrame(content_frame, text="Customer Information", font=('Arial', 10, 'bold'))
        customer_frame.pack(fill='x', pady=(0, 15))
        
        customer_info = tk.Frame(customer_frame, padx=15, pady=10)
        customer_info.pack(fill='x')
        
        tk.Label(customer_info, text=f"Name: {self.selected_customer.name}", font=('Arial', 10)).pack(anchor='w', pady=2)
        tk.Label(customer_info, text=f"Phone: {self.selected_customer.phone}", font=('Arial', 10)).pack(anchor='w', pady=2)
        if self.selected_customer.email:
            tk.Label(customer_info, text=f"Email: {self.selected_customer.email}", font=('Arial', 10)).pack(anchor='w', pady=2)
        
        # Sale Information
        sale_frame = tk.LabelFrame(content_frame, text="Sale Information", font=('Arial', 10, 'bold'))
        sale_frame.pack(fill='x', pady=(0, 15))
        
        sale_info = tk.Frame(sale_frame, padx=15, pady=10)
        sale_info.pack(fill='x')
        
        tk.Label(sale_info, text=f"Bill Number: {selected_sale.bill_number}", font=('Arial', 10, 'bold')).pack(anchor='w', pady=2)
        tk.Label(sale_info, text=f"Date: {selected_sale.sale_date.strftime('%Y-%m-%d %H:%M:%S')}", font=('Arial', 10)).pack(anchor='w', pady=2)
        tk.Label(sale_info, text=f"Payment Method: {selected_sale.payment_type}", font=('Arial', 10)).pack(anchor='w', pady=2)
        tk.Label(sale_info, text=f"Cashier ID: {selected_sale.cashier_id}", font=('Arial', 10)).pack(anchor='w', pady=2)
        
        # Items Table
        items_frame = tk.LabelFrame(content_frame, text="Items Purchased", font=('Arial', 10, 'bold'))
        items_frame.pack(fill='both', expand=True, pady=(0, 15))
        
        items_tree_frame = tk.Frame(items_frame, padx=10, pady=10)
        items_tree_frame.pack(fill='both', expand=True)
        
        items_scrollbar = ttk.Scrollbar(items_tree_frame)
        items_scrollbar.pack(side='right', fill='y')
        
        items_tree = ttk.Treeview(
            items_tree_frame,
            columns=('product', 'qty', 'price', 'total'),
            show='headings',
            yscrollcommand=items_scrollbar.set,
            height=6
        )
        
        items_tree.heading('product', text='Product')
        items_tree.heading('qty', text='Quantity')
        items_tree.heading('price', text='Unit Price')
        items_tree.heading('total', text='Line Total')
        
        items_tree.column('product', width=250)
        items_tree.column('qty', width=80, anchor='center')
        items_tree.column('price', width=100, anchor='e')
        items_tree.column('total', width=100, anchor='e')
        
        for item in selected_sale.items:
            items_tree.insert('', 'end', values=(
                item.product_name,
                item.quantity,
                f"Rs {item.unit_price:.2f}",
                f"Rs {item.line_total:.2f}"
            ))
        
        items_tree.pack(side='left', fill='both', expand=True)
        items_scrollbar.config(command=items_tree.yview)
        
        # Payment Summary
        payment_frame = tk.LabelFrame(content_frame, text="Payment Summary", font=('Arial', 10, 'bold'))
        payment_frame.pack(fill='x', pady=(0, 15))
        
        payment_info = tk.Frame(payment_frame, padx=15, pady=10, bg='#f5f5f5')
        payment_info.pack(fill='x')
        
        tk.Label(payment_info, text=f"Subtotal:", font=('Arial', 10), bg='#f5f5f5', anchor='w').grid(row=0, column=0, sticky='w', pady=2)
        tk.Label(payment_info, text=f"Rs {selected_sale.subtotal:.2f}", font=('Arial', 10), bg='#f5f5f5', anchor='e').grid(row=0, column=1, sticky='e', pady=2)
        
        tk.Label(payment_info, text=f"Tax:", font=('Arial', 10), bg='#f5f5f5', anchor='w').grid(row=1, column=0, sticky='w', pady=2)
        tk.Label(payment_info, text=f"Rs {selected_sale.tax_amount:.2f}", font=('Arial', 10), bg='#f5f5f5', anchor='e').grid(row=1, column=1, sticky='e', pady=2)
        
        tk.Label(payment_info, text=f"Total:", font=('Arial', 11, 'bold'), bg='#f5f5f5', anchor='w').grid(row=2, column=0, sticky='w', pady=5)
        tk.Label(payment_info, text=f"Rs {selected_sale.total:.2f}", font=('Arial', 11, 'bold'), bg='#f5f5f5', fg='#4CAF50', anchor='e').grid(row=2, column=1, sticky='e', pady=5)
        
        # Separator
        ttk.Separator(payment_info, orient='horizontal').grid(row=3, column=0, columnspan=2, sticky='ew', pady=5)
        
        tk.Label(payment_info, text=f"Amount Paid:", font=('Arial', 10), bg='#f5f5f5', anchor='w').grid(row=4, column=0, sticky='w', pady=2)
        tk.Label(payment_info, text=f"Rs {selected_sale.amount_paid:.2f}", font=('Arial', 10), bg='#f5f5f5', fg='#2196F3', anchor='e').grid(row=4, column=1, sticky='e', pady=2)
        
        tk.Label(payment_info, text=f"Amount Due:", font=('Arial', 11, 'bold'), bg='#f5f5f5', anchor='w').grid(row=5, column=0, sticky='w', pady=2)
        due_color = 'red' if selected_sale.amount_due > 0 else 'green'
        tk.Label(payment_info, text=f"Rs {selected_sale.amount_due:.2f}", font=('Arial', 11, 'bold'), bg='#f5f5f5', fg=due_color, anchor='e').grid(row=5, column=1, sticky='e', pady=2)
        
        tk.Label(payment_info, text=f"Payment Status:", font=('Arial', 10, 'bold'), bg='#f5f5f5', anchor='w').grid(row=6, column=0, sticky='w', pady=5)
        status_color = {'Paid': 'green', 'Partial': 'orange', 'Unpaid': 'red'}.get(selected_sale.payment_status, 'black')
        tk.Label(payment_info, text=selected_sale.payment_status, font=('Arial', 10, 'bold'), bg='#f5f5f5', fg=status_color, anchor='e').grid(row=6, column=1, sticky='e', pady=5)
        
        payment_info.grid_columnconfigure(1, weight=1)
        
        # Close button
        close_btn = tk.Button(
            content_frame,
            text="Close",
            command=dialog.destroy,
            bg='#757575',
            fg='white',
            font=('Arial', 10),
            padx=20,
            pady=8
        )
        close_btn.pack(pady=10)
        
        # Pack canvas and scrollbar
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Set dialog size and center
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        dialog.minsize(600, 500)


class CustomerSelectionDialog:
    """Dialog for selecting a customer from the database."""
    
    def __init__(self, parent, customer_service: CustomerService):
        """Initialize customer selection dialog.
        
        Args:
            parent: Parent window
            customer_service: Customer service instance
        """
        self.customer_service = customer_service
        self.selected_customer = None
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Select Customer")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Set size
        dialog_width = 600
        dialog_height = 500
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        
        self.setup_ui()
        self.load_customers()
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def setup_ui(self):
        """Setup the dialog UI."""
        # Header
        header_frame = tk.Frame(self.dialog, bg='#4CAF50', height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="Select Customer",
            font=('Arial', 14, 'bold'),
            bg='#4CAF50',
            fg='white'
        ).pack(side='left', padx=20, pady=10)
        
        # Search section
        search_frame = tk.Frame(self.dialog)
        search_frame.pack(fill='x', padx=15, pady=10)
        
        tk.Label(search_frame, text="Search:", font=('Arial', 10)).pack(side='left', padx=(0, 5))
        
        self.search_entry = tk.Entry(search_frame, font=('Arial', 10))
        self.search_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_customers())
        
        search_btn = tk.Button(
            search_frame,
            text="Search",
            command=self.search_customers,
            bg='#2196F3',
            fg='white',
            padx=10,
            pady=3
        )
        search_btn.pack(side='left')
        
        # Customers list
        list_frame = tk.Frame(self.dialog)
        list_frame.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.customers_tree = ttk.Treeview(
            list_frame,
            columns=('name', 'phone', 'balance'),
            show='headings',
            yscrollcommand=scrollbar.set
        )
        
        self.customers_tree.heading('name', text='Customer Name')
        self.customers_tree.heading('phone', text='Phone')
        self.customers_tree.heading('balance', text='Balance')
        
        self.customers_tree.column('name', width=250)
        self.customers_tree.column('phone', width=120)
        self.customers_tree.column('balance', width=100, anchor='e')
        
        self.customers_tree.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.customers_tree.yview)
        
        # Bind double-click to select
        self.customers_tree.bind('<Double-1>', lambda e: self.select_customer())
        
        # Buttons
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        select_btn = tk.Button(
            button_frame,
            text="Select Customer",
            command=self.select_customer,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=8
        )
        select_btn.pack(side='left', padx=(0, 5))
        
        cancel_btn = tk.Button(
            button_frame,
            text="Cancel",
            command=self.dialog.destroy,
            bg='#757575',
            fg='white',
            font=('Arial', 10),
            padx=20,
            pady=8
        )
        cancel_btn.pack(side='left')
    
    def load_customers(self):
        """Load all customers."""
        try:
            customers = self.customer_service.list_customers()
            self.display_customers(customers)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load customers: {str(e)}")
    
    def search_customers(self):
        """Search customers by query."""
        query = self.search_entry.get().strip()
        
        try:
            if query:
                customers = self.customer_service.search_customers(query)
            else:
                customers = self.customer_service.list_customers()
            
            self.display_customers(customers)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search customers: {str(e)}")
    
    def display_customers(self, customers):
        """Display customers in the tree."""
        # Clear existing items
        for item in self.customers_tree.get_children():
            self.customers_tree.delete(item)
        
        # Add customers
        for customer in customers:
            self.customers_tree.insert('', 'end', values=(
                customer.name,
                customer.phone,
                f"Rs {customer.total_balance_due:.2f}"
            ), tags=(customer.customer_id,))
    
    def select_customer(self):
        """Select the highlighted customer and close dialog."""
        selection = self.customers_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a customer")
            return
        
        # Get customer ID from tags
        item = self.customers_tree.item(selection[0])
        customer_id = int(item['tags'][0])
        
        # Get customer object
        try:
            self.selected_customer = self.customer_service.get_customer(customer_id)
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get customer: {str(e)}")
