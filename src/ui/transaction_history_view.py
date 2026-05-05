"""Transaction history view for detailed transaction management."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from tkcalendar import DateEntry


class TransactionHistoryView:
    """View for transaction history and management."""
    
    def __init__(self, parent, reporting_service, logger):
        """Initialize the transaction history view.
        
        Args:
            parent: Parent frame
            reporting_service: ReportingService instance
            logger: Logger instance
        """
        self.parent = parent
        self.reporting_service = reporting_service
        self.logger = logger
        
        self.setup_ui()
        self.load_month_transactions()  # Load monthly transactions by default
    
    def setup_ui(self):
        """Setup the transaction history UI with professional styling."""
        # Main container - Reduced padding for more space
        main_frame = tk.Frame(self.parent)
        main_frame.pack(fill='both', expand=True, padx=8, pady=8)
        
        # Compact header section with title and date filters
        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 8))
        
        # Title - Smaller font
        title_label = tk.Label(
            header_frame,
            text="📋 Transaction History",
            font=('Arial', 14, 'bold'),
            fg='#2C3E50'
        )
        title_label.pack(side='left')
        
        # Date range selector - More compact
        date_frame = tk.Frame(header_frame)
        date_frame.pack(side='right')
        
        tk.Label(date_frame, text="From:", font=('Arial', 9)).pack(side='left', padx=(0, 3))
        self.from_date = DateEntry(date_frame, width=10, background='#2C3E50', foreground='white', borderwidth=1)
        self.from_date.pack(side='left', padx=(0, 10))
        
        tk.Label(date_frame, text="To:", font=('Arial', 9)).pack(side='left', padx=(0, 3))
        self.to_date = DateEntry(date_frame, width=10, background='#2C3E50', foreground='white', borderwidth=1)
        self.to_date.pack(side='left', padx=(0, 10))
        
        # Generate button - Smaller
        generate_btn = tk.Button(
            date_frame,
            text="Load",
            command=self.load_custom_transactions,
            bg='#2C3E50',
            fg='white',
            padx=10,
            pady=4,
            font=('Arial', 8, 'bold'),
            relief='flat',
            cursor='hand2'
        )
        generate_btn.pack(side='left')
        
        # Compact filter and action section - Combined into one row
        filter_frame = tk.Frame(main_frame)
        filter_frame.pack(fill='x', pady=(0, 8))
        
        # Quick date buttons - Smaller and inline
        today_btn = tk.Button(
            filter_frame,
            text="Today",
            command=self.load_today_transactions,
            bg='#E0E0E0',
            fg='#333333',
            padx=8,
            pady=3,
            font=('Arial', 8),
            relief='flat',
            cursor='hand2'
        )
        today_btn.pack(side='left', padx=(0, 3))
        
        week_btn = tk.Button(
            filter_frame,
            text="Week",
            command=self.load_week_transactions,
            bg='#E0E0E0',
            fg='#333333',
            padx=8,
            pady=3,
            font=('Arial', 8),
            relief='flat',
            cursor='hand2'
        )
        week_btn.pack(side='left', padx=(0, 3))
        
        month_btn = tk.Button(
            filter_frame,
            text="Month",
            command=self.load_month_transactions,
            bg='#E0E0E0',
            fg='#333333',
            padx=8,
            pady=3,
            font=('Arial', 8),
            relief='flat',
            cursor='hand2'
        )
        month_btn.pack(side='left', padx=(0, 15))
        
        # Payment Status Filter - Compact inline
        tk.Label(filter_frame, text="Status:", font=('Arial', 9, 'bold')).pack(side='left', padx=(0, 5))
        
        self.payment_status_var = tk.StringVar(value="All")
        payment_status_options = ["All", "Paid", "Partial", "Unpaid"]
        
        for status in payment_status_options:
            rb = tk.Radiobutton(
                filter_frame,
                text=status,
                variable=self.payment_status_var,
                value=status,
                font=('Arial', 8),
                command=self.apply_payment_status_filter
            )
            rb.pack(side='left', padx=(0, 8))
        
        # Action buttons - Right side
        action_buttons = tk.Frame(filter_frame)
        action_buttons.pack(side='right')
        
        # View Details button - Improved styling
        details_btn = tk.Button(
            action_buttons,
            text="👁️ Details",
            command=self.show_transaction_details,
            bg='#2C3E50',
            fg='white',
            padx=10,
            pady=3,
            font=('Arial', 8, 'bold'),
            relief='flat',
            cursor='hand2',
            activebackground='#1A252F',
            activeforeground='white'
        )
        details_btn.pack(side='left', padx=(0, 5))
        
        # Delete button - Improved styling
        delete_btn = tk.Button(
            action_buttons,
            text="🗑️ Delete",
            command=self.delete_selected_transaction,
            bg='#E74C3C',
            fg='white',
            padx=10,
            pady=3,
            font=('Arial', 8, 'bold'),
            relief='flat',
            cursor='hand2',
            activebackground='#C0392B',
            activeforeground='white'
        )
        delete_btn.pack(side='left')
        
        # Search bar - Separate compact row
        search_frame = tk.Frame(main_frame)
        search_frame.pack(fill='x', pady=(0, 8))
        
        search_container = tk.Frame(search_frame, bg='white', relief='solid', borderwidth=1)
        search_container.pack(fill='x')
        
        tk.Label(
            search_container,
            text="🔍",
            font=('Arial', 12),
            bg='white'
        ).pack(side='left', padx=(8, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.filter_transactions())
        
        search_entry = tk.Entry(
            search_container,
            textvariable=self.search_var,
            font=('Arial', 9),
            relief='flat',
            bg='white',
            fg='#2C3E50'
        )
        search_entry.pack(side='left', fill='x', expand=True, padx=(0, 5), ipady=4)
        
        tk.Label(
            search_container,
            text="Search by Bill Number or Customer Name",
            font=('Arial', 8),
            bg='white',
            fg='#ADB5BD'
        ).pack(side='right', padx=(0, 8))
        
        # Transaction Table Container - Maximized space
        table_container = tk.Frame(main_frame)
        table_container.pack(fill='both', expand=True)
        
        # Compact table header
        table_header = tk.Frame(table_container, bg='#F8F9FA')
        table_header.pack(fill='x', pady=(0, 1))
        
        tk.Label(
            table_header,
            text="Transaction Records",
            font=('Arial', 10, 'bold'),
            bg='#F8F9FA',
            fg='#2C3E50'
        ).pack(side='left', padx=5, pady=4)
        
        # Transaction count label - Smaller
        self.transaction_count_label = tk.Label(
            table_header,
            text="0 transactions",
            font=('Arial', 9),
            bg='#F8F9FA',
            fg='#6C757D'
        )
        self.transaction_count_label.pack(side='right', padx=5)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(table_container)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview - Increased height and reduced padding
        columns = ('Bill No', 'Date', 'Time', 'Customer', 'Payment', 'Status', 'Items', 'Revenue', 'Profit')
        self.transaction_tree = ttk.Treeview(
            table_container,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=25  # Increased from 18 to 25
        )
        scrollbar.config(command=self.transaction_tree.yview)
        
        # Configure columns - Optimized widths
        headers_config = {
            'Bill No': ('Bill #', 90, 'center'),
            'Date': ('Date', 80, 'center'),
            'Time': ('Time', 65, 'center'),
            'Customer': ('Customer', 120, 'w'),
            'Payment': ('Payment', 75, 'center'),
            'Status': ('Status', 70, 'center'),
            'Items': ('Items', 45, 'center'),
            'Revenue': ('Revenue', 85, 'e'),
            'Profit': ('Profit', 85, 'e')
        }
        
        for col, (header, width, anchor) in headers_config.items():
            self.transaction_tree.heading(col, text=header)
            self.transaction_tree.column(col, width=width, anchor=anchor)
        
        # Configure zebra striping tags
        self.transaction_tree.tag_configure('oddrow', background='white')
        self.transaction_tree.tag_configure('evenrow', background='#F8F9FA')
        
        # Configure payment status tags
        self.transaction_tree.tag_configure('paid', foreground='#4CAF50')
        self.transaction_tree.tag_configure('partial', foreground='#FF9800')
        self.transaction_tree.tag_configure('unpaid', foreground='#f44336')
        
        self.transaction_tree.pack(fill='both', expand=True, padx=5, pady=(0, 5))
        
        # Empty state label (hidden by default)
        self.empty_state_label = tk.Label(
            table_container,
            text="📭 No transactions found for this period",
            font=('Arial', 11),
            fg='#888888',
            bg='white'
        )
        
        # Store all transactions for filtering
        self.all_transactions = []
        
        # Bind double-click to show details
        self.transaction_tree.bind('<Double-1>', lambda e: self.show_transaction_details())
    
    def load_today_transactions(self):
        """Load today's transactions."""
        today = datetime.now().date()
        self.from_date.set_date(today)
        self.to_date.set_date(today)
        self.load_custom_transactions()
    
    def load_week_transactions(self):
        """Load this week's transactions."""
        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())
        self.from_date.set_date(week_start)
        self.to_date.set_date(today)
        self.load_custom_transactions()
    
    def load_month_transactions(self):
        """Load this month's transactions."""
        today = datetime.now().date()
        month_start = today.replace(day=1)
        self.from_date.set_date(month_start)
        self.to_date.set_date(today)
        self.load_custom_transactions()
    
    def load_custom_transactions(self):
        """Load transactions for selected date range."""
        try:
            # Get dates
            from_date = self.from_date.get_date()
            to_date = self.to_date.get_date()
            
            # Validate date range
            if from_date > to_date:
                messagebox.showerror("Invalid Date Range", "From date must be before or equal to To date")
                return
            
            # Convert dates to datetime with time ranges
            from_datetime = datetime.combine(from_date, datetime.min.time())
            to_datetime = datetime.combine(to_date, datetime.max.time())
            
            # Get transaction history
            transactions = self.reporting_service.get_transaction_history(from_datetime, to_datetime)
            
            # Store all transactions for filtering
            self.all_transactions = transactions
            
            # Display transactions
            self.display_transactions(transactions)
            
            # Update transaction count
            self.transaction_count_label.config(text=f"{len(transactions)} transactions")
            
            self.logger.info(f"Loaded {len(transactions)} transactions for {from_date} to {to_date}")
        
        except Exception as e:
            self.logger.error(f"Failed to load transactions: {e}")
            messagebox.showerror("Error", f"Failed to load transactions: {e}")
    
    def display_transactions(self, transactions):
        """Display transactions in the treeview."""
        # Clear current items
        for item in self.transaction_tree.get_children():
            self.transaction_tree.delete(item)
        
        # Show empty state or display transactions
        if not transactions:
            self.transaction_tree.pack_forget()
            self.empty_state_label.place(relx=0.5, rely=0.5, anchor='center')
        else:
            self.empty_state_label.place_forget()
            self.transaction_tree.pack(fill='both', expand=True, padx=5, pady=(0, 5))
            
            # Display transactions with zebra striping
            for idx, sale in enumerate(transactions):
                sale_date = sale.sale_date if isinstance(sale.sale_date, datetime) else datetime.fromisoformat(sale.sale_date)
                date_str = sale_date.strftime('%Y-%m-%d')
                time_str = sale_date.strftime('%H:%M:%S')
                
                profit = sale.get_total_profit()
                
                # Determine payment status
                if hasattr(sale, 'amount_due') and sale.amount_due is not None:
                    if sale.amount_due <= 0:
                        payment_status = "Paid"
                        status_tag = 'paid'
                    elif sale.amount_due >= sale.total:
                        payment_status = "Unpaid"
                        status_tag = 'unpaid'
                    else:
                        payment_status = "Partial"
                        status_tag = 'partial'
                else:
                    # For cash sales or when amount_due is not available
                    payment_status = "Paid" if sale.payment_type.lower() == 'cash' else "Unknown"
                    status_tag = 'paid' if payment_status == "Paid" else 'unpaid'
                
                # Alternate row colors and payment status
                row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                tags = (row_tag, status_tag)
                
                self.transaction_tree.insert('', 'end', values=(
                    sale.bill_number,
                    date_str,
                    time_str,
                    sale.customer_name,
                    sale.payment_type,
                    payment_status,
                    len(sale.items),
                    f"Rs {sale.total:.2f}",
                    f"Rs {profit:.2f}"
                ), tags=tags)
    
    def filter_transactions(self):
        """Filter transactions based on search query."""
        search_query = self.search_var.get().lower().strip()
        
        # Filter transactions
        if not search_query:
            filtered = self.all_transactions
        else:
            filtered = [
                sale for sale in self.all_transactions
                if search_query in sale.bill_number.lower() or search_query in sale.customer_name.lower()
            ]
        
        # Display filtered transactions
        self.display_transactions(filtered)
        
        # Update count
        if search_query:
            self.transaction_count_label.config(text=f"{len(filtered)} of {len(self.all_transactions)} transactions")
        else:
            self.transaction_count_label.config(text=f"{len(self.all_transactions)} transactions")
    def apply_payment_status_filter(self):
        """Apply payment status filter to transaction history."""
        try:
            from_date = self.from_date.get_date()
            to_date = self.to_date.get_date()

            start_datetime = datetime.combine(from_date, datetime.min.time())
            end_datetime = datetime.combine(to_date, datetime.max.time())

            # Get selected filter
            filter_status = self.payment_status_var.get()

            # Get filtered sales
            if filter_status == "All":
                sales = self.reporting_service.get_sales_by_payment_status(start_datetime, end_datetime, None)
            else:
                sales = self.reporting_service.get_sales_by_payment_status(start_datetime, end_datetime, filter_status)

            # Store transactions for search filtering
            self.all_transactions = sales

            # Display filtered transactions
            self.display_transactions(sales)

            # Update count
            self.transaction_count_label.config(text=f"{len(sales)} transactions")

        except Exception as e:
            self.logger.error(f"Failed to apply payment status filter: {e}")
            messagebox.showerror("Error", f"Failed to apply filter: {e}")
    
    def show_transaction_details(self):
        """Show detailed view of selected transaction."""
        selection = self.transaction_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a transaction to view details")
            return
        
        # Get bill number
        item = self.transaction_tree.item(selection[0])
        bill_number = item['values'][0]
        
        try:
            # Get transaction details
            sale = self.reporting_service.get_transaction_details(bill_number)
            
            # Create details dialog (reuse from reports view logic)
            self._show_transaction_details_dialog(sale)
        
        except Exception as e:
            self.logger.error(f"Failed to get transaction details: {e}")
            messagebox.showerror("Error", f"Failed to get transaction details: {e}")
    
    def _show_transaction_details_dialog(self, sale):
        """Show transaction details in a dialog."""
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Transaction Details - {sale.bill_number}")
        dialog.transient(self.parent)
        dialog.geometry("550x500")
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (550 // 2)
        y = (dialog.winfo_screenheight() // 2) - (500 // 2)
        dialog.geometry(f"550x500+{x}+{y}")
        
        # Header
        header_frame = tk.Frame(dialog, bg='#2C3E50', height=45)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text=f"📄 {sale.bill_number}",
            font=('Arial', 12, 'bold'),
            bg='#2C3E50',
            fg='white'
        ).pack(side='left', padx=15, pady=10)
        
        sale_date = sale.sale_date if isinstance(sale.sale_date, datetime) else datetime.fromisoformat(sale.sale_date)
        
        tk.Label(
            header_frame,
            text=sale_date.strftime('%Y-%m-%d %H:%M:%S'),
            font=('Arial', 9),
            bg='#2C3E50',
            fg='#CCCCCC'
        ).pack(side='right', padx=15)
        
        # Details content
        details_frame = tk.Frame(dialog, bg='white')
        details_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        # Customer info
        info_frame = tk.Frame(details_frame, bg='white')
        info_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(info_frame, text="Customer:", font=('Arial', 10, 'bold'), bg='white').pack(side='left')
        tk.Label(info_frame, text=sale.customer_name, font=('Arial', 10), bg='white').pack(side='left', padx=(10, 0))
        
        tk.Label(info_frame, text="Payment:", font=('Arial', 10, 'bold'), bg='white').pack(side='left', padx=(30, 0))
        tk.Label(info_frame, text=sale.payment_type, font=('Arial', 10), bg='white').pack(side='left', padx=(10, 0))
        
        # Items table
        tk.Label(details_frame, text="Items:", font=('Arial', 10, 'bold'), bg='white').pack(anchor='w', pady=(10, 5))
        
        # Items scrollable frame
        items_frame = tk.Frame(details_frame, bg='white', relief='solid', borderwidth=1)
        items_frame.pack(fill='both', expand=True)
        
        items_scrollbar = tk.Scrollbar(items_frame)
        items_scrollbar.pack(side='right', fill='y')
        
        items_tree = ttk.Treeview(
            items_frame,
            columns=('Product', 'Qty', 'Price', 'Total'),
            show='headings',
            yscrollcommand=items_scrollbar.set,
            height=10
        )
        items_scrollbar.config(command=items_tree.yview)
        
        items_tree.heading('Product', text='Product')
        items_tree.heading('Qty', text='Qty')
        items_tree.heading('Price', text='Unit Price')
        items_tree.heading('Total', text='Total')
        
        items_tree.column('Product', width=200)
        items_tree.column('Qty', width=60, anchor='center')
        items_tree.column('Price', width=80, anchor='e')
        items_tree.column('Total', width=80, anchor='e')
        
        for item in sale.items:
            items_tree.insert('', 'end', values=(
                item.product_name,
                item.quantity,
                f"Rs {item.unit_price:.2f}",
                f"Rs {item.line_total:.2f}"
            ))
        
        items_tree.pack(fill='both', expand=True)
        
        # Totals
        totals_frame = tk.Frame(details_frame, bg='white')
        totals_frame.pack(fill='x', pady=(10, 0))
        
        tk.Label(totals_frame, text=f"Total: Rs {sale.total:.2f}", font=('Arial', 12, 'bold'), bg='white').pack(side='right')
        
        # Close button
        tk.Button(
            details_frame,
            text="Close",
            command=dialog.destroy,
            bg='#6C757D',
            fg='white',
            padx=20,
            pady=5
        ).pack(pady=(10, 0))
    
    def delete_selected_transaction(self):
        """Delete selected transaction (placeholder - implement based on business rules)."""
        selection = self.transaction_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a transaction to delete")
            return
        
        # Get bill number
        item = self.transaction_tree.item(selection[0])
        bill_number = item['values'][0]
        
        # Confirm deletion
        result = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete transaction {bill_number}?\n\nThis action cannot be undone."
        )
        
        if result:
            messagebox.showinfo("Feature Not Implemented", "Transaction deletion feature is not yet implemented for data integrity reasons.")
