"""Reports view for sales analysis."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from tkcalendar import DateEntry


class ReportsView:
    """View for sales reports and analytics."""
    
    def __init__(self, parent, reporting_service, logger):
        """Initialize the reports view.
        
        Args:
            parent: Parent frame
            reporting_service: ReportingService instance
            logger: Logger instance
        """
        self.parent = parent
        self.reporting_service = reporting_service
        self.logger = logger
        
        self.setup_ui()
        self.load_month_report()  # Load monthly report by default
    
    def setup_ui(self):
        """Setup the reports UI."""
        # Main container
        main_frame = tk.Frame(self.parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Top section - Date range selector
        top_frame = tk.Frame(main_frame)
        top_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(top_frame, text="From:", font=('Arial', 10)).pack(side='left', padx=(0, 5))
        self.from_date = DateEntry(top_frame, width=12, background='#2C3E50', foreground='white', borderwidth=2)
        self.from_date.pack(side='left', padx=(0, 20))
        
        tk.Label(top_frame, text="To:", font=('Arial', 10)).pack(side='left', padx=(0, 5))
        self.to_date = DateEntry(top_frame, width=12, background='#2C3E50', foreground='white', borderwidth=2)
        self.to_date.pack(side='left', padx=(0, 20))
        
        # Quick date range buttons - subtle gray
        today_btn = tk.Button(
            top_frame,
            text="Today",
            command=self.load_today_report,
            bg='#E0E0E0',
            fg='#333333',
            padx=12,
            pady=5,
            font=('Arial', 9),
            relief='flat',
            cursor='hand2'
        )
        today_btn.pack(side='left', padx=(0, 5))
        
        week_btn = tk.Button(
            top_frame,
            text="This Week",
            command=self.load_week_report,
            bg='#E0E0E0',
            fg='#333333',
            padx=12,
            pady=5,
            font=('Arial', 9),
            relief='flat',
            cursor='hand2'
        )
        week_btn.pack(side='left', padx=(0, 5))
        
        month_btn = tk.Button(
            top_frame,
            text="This Month",
            command=self.load_month_report,
            bg='#E0E0E0',
            fg='#333333',
            padx=12,
            pady=5,
            font=('Arial', 9),
            relief='flat',
            cursor='hand2'
        )
        month_btn.pack(side='left', padx=(0, 15))
        
        # Primary action button - Navy Blue
        generate_btn = tk.Button(
            top_frame,
            text="Generate Report",
            command=self.generate_custom_report,
            bg='#2C3E50',
            fg='white',
            padx=15,
            pady=5,
            font=('Arial', 9, 'bold'),
            relief='flat',
            cursor='hand2'
        )
        generate_btn.pack(side='left', padx=(0, 5))
        
        # Export button - outlined style
        export_btn = tk.Button(
            top_frame,
            text="📊 Export Data",
            command=self.export_itemized_data,
            bg='white',
            fg='#2C3E50',
            padx=15,
            pady=5,
            font=('Arial', 9),
            relief='solid',
            borderwidth=1,
            cursor='hand2'
        )
        export_btn.pack(side='left', padx=(0, 10))
        
        # Sales Summary - Compact KPI Cards
        summary_frame = tk.Frame(main_frame, bg='#F5F5F5')
        summary_frame.pack(fill='x', pady=(0, 8))
        
        tk.Label(
            summary_frame,
            text="Sales Summary",
            font=('Arial', 10, 'bold'),
            bg='#F5F5F5',
            fg='#333333'
        ).pack(anchor='w', padx=15, pady=(8, 5))
        
        # KPI Cards Container
        cards_container = tk.Frame(summary_frame, bg='#F5F5F5')
        cards_container.pack(fill='x', padx=15, pady=(0, 8))
        
        # Helper function to create KPI card
        def create_kpi_card(parent, icon, label_text, value_var_name, color):
            card = tk.Frame(parent, bg='white', relief='solid', borderwidth=1)
            card.pack(side='left', fill='both', expand=True, padx=3)
            
            inner = tk.Frame(card, bg='white')
            inner.pack(fill='both', expand=True, padx=8, pady=6)
            
            # Icon and label row
            top_row = tk.Frame(inner, bg='white')
            top_row.pack(fill='x')
            
            tk.Label(
                top_row,
                text=icon,
                font=('Arial', 14),
                bg='white',
                fg=color
            ).pack(side='left', padx=(0, 6))
            
            tk.Label(
                top_row,
                text=label_text,
                font=('Arial', 8),
                bg='white',
                fg='#888888'
            ).pack(side='left')
            
            # Value label
            value_label = tk.Label(
                inner,
                text="Rs 0.00" if "Rs" in label_text or "Revenue" in label_text or "Profit" in label_text or "Avg" in label_text else "0",
                font=('Arial', 14, 'bold'),
                bg='white',
                fg='#333333'
            )
            value_label.pack(anchor='w', pady=(4, 0))
            
            setattr(self, value_var_name, value_label)
            return card
        
        # Row 1: Main KPIs
        row1 = tk.Frame(cards_container, bg='#F5F5F5')
        row1.pack(fill='x', pady=(0, 3))
        
        create_kpi_card(row1, "💰", "Total Revenue", "total_sales_label", "#4CAF50")
        create_kpi_card(row1, "📈", "Total Profit", "total_profit_label", "#2196F3")
        create_kpi_card(row1, "🛒", "Orders Completed", "transaction_count_label", "#FF9800")
        create_kpi_card(row1, "📊", "Avg Order Value", "avg_sale_label", "#9C27B0")
        
        # Row 2: Payment Method Breakdown (compact badges)
        payment_row = tk.Frame(summary_frame, bg='#F5F5F5')
        payment_row.pack(fill='x', padx=15, pady=(0, 8))
        
        tk.Label(
            payment_row,
            text="Payment Methods:",
            font=('Arial', 8),
            bg='#F5F5F5',
            fg='#666666'
        ).pack(side='left', padx=(0, 10))
        
        # Cash
        cash_badge = tk.Frame(payment_row, bg='#E8F5E9', relief='flat')
        cash_badge.pack(side='left', padx=3)
        self.cash_count_label = tk.Label(
            cash_badge,
            text="💵 Cash: 0",
            font=('Arial', 8),
            bg='#E8F5E9',
            fg='#2E7D32'
        )
        self.cash_count_label.pack(padx=8, pady=3)
        
        # Card
        card_badge = tk.Frame(payment_row, bg='#E3F2FD', relief='flat')
        card_badge.pack(side='left', padx=3)
        self.card_count_label = tk.Label(
            card_badge,
            text="💳 Card: 0",
            font=('Arial', 8),
            bg='#E3F2FD',
            fg='#1565C0'
        )
        self.card_count_label.pack(padx=8, pady=3)
        
        # Mobile
        mobile_badge = tk.Frame(payment_row, bg='#F3E5F5', relief='flat')
        mobile_badge.pack(side='left', padx=3)
        self.mobile_count_label = tk.Label(
            mobile_badge,
            text="📱 Mobile: 0",
            font=('Arial', 8),
            bg='#F3E5F5',
            fg='#6A1B9A'
        )
        self.mobile_count_label.pack(padx=8, pady=3)
        
        # Credit Sales Section - Compact
        credit_frame = tk.LabelFrame(main_frame, text="Credit Sales & Due Payments", font=('Arial', 10, 'bold'))
        credit_frame.pack(fill='x', pady=(0, 8))
        
        credit_inner = tk.Frame(credit_frame, padx=15, pady=8)
        credit_inner.pack(fill='x')
        
        # Single row with all info
        credit_row = tk.Frame(credit_inner)
        credit_row.pack(fill='x')
        
        self.outstanding_credit_label = tk.Label(
            credit_row,
            text="Total Due Payment: Rs 0.00",
            font=('Arial', 10, 'bold'),
            fg='#f44336'
        )
        self.outstanding_credit_label.pack(side='left', padx=(0, 20))
        
        self.customers_with_balance_label = tk.Label(
            credit_row,
            text="Customers with Balance: 0",
            font=('Arial', 10, 'bold'),
            fg='#FF9800'
        )
        self.customers_with_balance_label.pack(side='left', padx=(0, 20))
        
        # Credit Sales Report Button - Navy Blue
        credit_report_btn = tk.Button(
            credit_row,
            text="📊 Credit Report",
            command=self.show_credit_sales_report,
            bg='#2C3E50',
            fg='white',
            padx=10,
            pady=2,
            font=('Arial', 8, 'bold'),
            relief='flat',
            cursor='hand2'
        )
        credit_report_btn.pack(side='left', padx=(0, 15))
        
        # Top 5 Sold Products Section - Compact
        top_products_frame = tk.LabelFrame(main_frame, text="Top 5 Sold Products", font=('Arial', 10, 'bold'))
        top_products_frame.pack(fill='x', pady=(0, 8))
        
        top_products_inner = tk.Frame(top_products_frame, padx=15, pady=8)
        top_products_inner.pack(fill='x')
        
        # Container for top products list
        self.top_products_container = tk.Frame(top_products_inner)
        self.top_products_container.pack(fill='x')
        

    
    def load_today_report(self):
        """Load today's sales report."""
        today = datetime.now().date()
        self.from_date.set_date(today)
        self.to_date.set_date(today)
        self.generate_custom_report()
    
    def load_week_report(self):
        """Load this week's sales report."""
        today = datetime.now().date()
        # Get Monday of current week
        week_start = today - timedelta(days=today.weekday())
        self.from_date.set_date(week_start)
        self.to_date.set_date(today)
        self.generate_custom_report()
    
    def load_month_report(self):
        """Load this month's sales report."""
        today = datetime.now().date()
        # Get first day of current month
        month_start = today.replace(day=1)
        self.from_date.set_date(month_start)
        self.to_date.set_date(today)
        self.generate_custom_report()
    
    def filter_transactions(self):
        """Filter transactions based on search query."""
        search_query = self.search_var.get().lower().strip()
        
        # Clear current items
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Filter transactions
        if not search_query:
            # Show all transactions
            filtered = self.all_transactions
        else:
            # Filter by bill number or customer name
            filtered = [
                sale for sale in self.all_transactions
                if search_query in sale.bill_number.lower() or search_query in sale.customer_name.lower()
            ]
        
        # Show empty state or display filtered transactions
        if not filtered:
            self.history_tree.pack_forget()
            empty_text = "🔍 No transactions match your search" if search_query else "📭 No transactions found for this period"
            self.empty_state_label.config(text=empty_text)
            self.empty_state_label.place(relx=0.5, rely=0.5, anchor='center')
        else:
            self.empty_state_label.place_forget()
            self.history_tree.pack(fill='both', expand=True, padx=5, pady=5)
            
            # Display filtered transactions with zebra striping
            for idx, sale in enumerate(filtered):
                sale_date = sale.sale_date if isinstance(sale.sale_date, datetime) else datetime.fromisoformat(sale.sale_date)
                date_str = sale_date.strftime('%Y-%m-%d')
                time_str = sale_date.strftime('%H:%M:%S')
                
                profit = sale.get_total_profit()
                
                # Alternate row colors
                row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                
                self.history_tree.insert('', 'end', values=(
                    sale.bill_number,
                    date_str,
                    time_str,
                    sale.customer_name,
                    sale.payment_type,
                    len(sale.items),
                    f"Rs {sale.total:.2f}",
                    f"Rs {profit:.2f}"
                ), tags=(row_tag,))
    
    def generate_custom_report(self):
        """Generate report for selected date range."""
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
            
            # Get sales summary (now returns dict with credit metrics)
            summary = self.reporting_service.get_sales_summary(from_datetime, to_datetime)
            
            # Get transaction history
            transactions = self.reporting_service.get_transaction_history(from_datetime, to_datetime)
            
            # Calculate totals including profit
            total_profit = sum(sale.get_total_profit() for sale in transactions)
            
            # Calculate payment method breakdown
            cash_count = sum(1 for sale in transactions if sale.payment_type == "Cash")
            card_count = sum(1 for sale in transactions if sale.payment_type == "Card")
            mobile_count = sum(1 for sale in transactions if sale.payment_type == "Mobile Payment")
            
            # Update summary labels (KPI cards show only values)
            self.total_sales_label.config(text=f"Rs {summary['total_sales']:.2f}")
            self.total_profit_label.config(text=f"Rs {total_profit:.2f}")
            self.transaction_count_label.config(text=f"{summary['transaction_count']}")
            
            avg_sale = summary['average_transaction'] if summary['average_transaction'] else 0
            self.avg_sale_label.config(text=f"Rs {avg_sale:.2f}")
            
            # Update payment breakdown (badges)
            self.cash_count_label.config(text=f"💵 Cash: {cash_count}")
            self.card_count_label.config(text=f"💳 Card: {card_count}")
            self.mobile_count_label.config(text=f"📱 Mobile: {mobile_count}")
            
            # Update credit sales metrics
            if 'total_outstanding_credit' in summary:
                self.outstanding_credit_label.config(text=f"Total Due Payment: Rs {summary['total_outstanding_credit']:.2f}")
                self.customers_with_balance_label.config(text=f"Customers with Balance: {summary['num_customers_with_balance']}")
            
            # Update top 5 sold products
            self.update_top_products_display(from_datetime, to_datetime)
            
            self.logger.info(f"Report generated for {from_date} to {to_date}: {summary['transaction_count']} orders, ${summary['total_sales']:.2f} revenue")
        
        except Exception as e:
            self.logger.error(f"Failed to generate report: {e}")
            messagebox.showerror("Error", f"Failed to generate report: {e}")
    
    def update_top_products_display(self, start_date, end_date):
        """Update the top 5 sold products display."""
        # Clear existing widgets
        for widget in self.top_products_container.winfo_children():
            widget.destroy()
        
        try:
            # Get top products data from reporting service
            product_performance = self.reporting_service.get_product_performance(start_date, end_date, limit=5)
            top_products = product_performance.get('best_by_quantity', [])
            
            if not top_products:
                tk.Label(
                    self.top_products_container,
                    text="📭 No sales data available for this period",
                    font=('Arial', 10),
                    fg='#888888'
                ).pack(pady=10)
                return
            
            # Create header row
            header_frame = tk.Frame(self.top_products_container)
            header_frame.pack(fill='x', pady=(0, 5))
            
            tk.Label(header_frame, text="Rank", font=('Arial', 9, 'bold'), width=6).pack(side='left')
            tk.Label(header_frame, text="Product Name", font=('Arial', 9, 'bold'), width=25, anchor='w').pack(side='left')
            tk.Label(header_frame, text="Qty Sold", font=('Arial', 9, 'bold'), width=10).pack(side='left')
            tk.Label(header_frame, text="Revenue", font=('Arial', 9, 'bold'), width=12).pack(side='left')
            tk.Label(header_frame, text="Profit", font=('Arial', 9, 'bold'), width=12).pack(side='left')
            
            # Create product rows
            for idx, (product_name, quantity, revenue, profit) in enumerate(top_products, 1):
                row_frame = tk.Frame(self.top_products_container)
                row_frame.pack(fill='x', pady=1)
                
                # Rank with medal emojis for top 3
                rank_text = f"🥇 {idx}" if idx == 1 else f"🥈 {idx}" if idx == 2 else f"🥉 {idx}" if idx == 3 else f"   {idx}"
                
                tk.Label(row_frame, text=rank_text, font=('Arial', 9), width=6).pack(side='left')
                tk.Label(row_frame, text=product_name[:22] + "..." if len(product_name) > 22 else product_name, 
                        font=('Arial', 9), width=25, anchor='w').pack(side='left')
                tk.Label(row_frame, text=f"{quantity:,}", font=('Arial', 9), width=10, fg='#2196F3').pack(side='left')
                tk.Label(row_frame, text=f"Rs {revenue:,.0f}", font=('Arial', 9), width=12, fg='#4CAF50').pack(side='left')
                tk.Label(row_frame, text=f"Rs {profit:,.0f}", font=('Arial', 9), width=12, fg='#FF9800').pack(side='left')
        
        except Exception as e:
            self.logger.error(f"Failed to update top products: {e}")
            tk.Label(
                self.top_products_container,
                text="❌ Error loading top products data",
                font=('Arial', 10),
                fg='#E74C3C'
            ).pack(pady=10)
    
    
    def show_transaction_details(self, event):
        """Show detailed view of selected transaction."""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a transaction to view details")
            return
        
        # Get bill number
        item = self.history_tree.item(selection[0])
        bill_number = item['values'][0]
        
        try:
            # Get transaction details
            sale = self.reporting_service.get_transaction_details(bill_number)
            
            # Create compact details dialog
            dialog = tk.Toplevel(self.parent)
            dialog.title(f"Bill Details - {bill_number}")
            dialog.transient(self.parent)
            dialog.geometry("550x500")
            dialog.resizable(False, False)
            
            # Center dialog
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (550 // 2)
            y = (dialog.winfo_screenheight() // 2) - (500 // 2)
            dialog.geometry(f"550x500+{x}+{y}")
            
            # Compact header - Navy Blue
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
            
            # sale_date is already a datetime object, no need to parse
            sale_date = sale.sale_date if isinstance(sale.sale_date, datetime) else datetime.fromisoformat(sale.sale_date)
            
            tk.Label(
                header_frame,
                text=sale_date.strftime('%Y-%m-%d %H:%M:%S'),
                font=('Arial', 9),
                bg='#2C3E50',
                fg='#CCCCCC'
            ).pack(side='right', padx=15)
            
            # Details container
            details_frame = tk.Frame(dialog, bg='white')
            details_frame.pack(fill='both', expand=True, padx=15, pady=10)
            
            # Info grid - compact
            info_grid = tk.Frame(details_frame, bg='white')
            info_grid.pack(fill='x', pady=(0, 10))
            
            # Row 1
            row1 = tk.Frame(info_grid, bg='white')
            row1.pack(fill='x', pady=2)
            
            tk.Label(row1, text="Customer:", font=('Arial', 9, 'bold'), bg='white', fg='#666666', width=12, anchor='w').pack(side='left')
            tk.Label(row1, text=sale.customer_name, font=('Arial', 9), bg='white', fg='#333333').pack(side='left')
            
            # Row 2
            row2 = tk.Frame(info_grid, bg='white')
            row2.pack(fill='x', pady=2)
            
            tk.Label(row2, text="Payment:", font=('Arial', 9, 'bold'), bg='white', fg='#666666', width=12, anchor='w').pack(side='left')
            
            # Payment badge
            payment_colors = {
                'Cash': ('#E8F5E9', '#2E7D32'),
                'Card': ('#E3F2FD', '#1565C0'),
                'Mobile Payment': ('#F3E5F5', '#6A1B9A')
            }
            bg_color, fg_color = payment_colors.get(sale.payment_type, ('#F5F5F5', '#333333'))
            
            payment_badge = tk.Frame(row2, bg=bg_color, relief='flat')
            payment_badge.pack(side='left')
            tk.Label(
                payment_badge,
                text=sale.payment_type,
                font=('Arial', 8, 'bold'),
                bg=bg_color,
                fg=fg_color
            ).pack(padx=8, pady=2)
            
            # Row 3
            row3 = tk.Frame(info_grid, bg='white')
            row3.pack(fill='x', pady=2)
            
            tk.Label(row3, text="Cashier ID:", font=('Arial', 9, 'bold'), bg='white', fg='#666666', width=12, anchor='w').pack(side='left')
            tk.Label(row3, text=sale.cashier_id, font=('Arial', 9), bg='white', fg='#333333').pack(side='left')
            
            # Separator
            tk.Frame(details_frame, height=1, bg='#E0E0E0').pack(fill='x', pady=10)
            
            # Items section header
            tk.Label(
                details_frame,
                text="Items Purchased",
                font=('Arial', 10, 'bold'),
                bg='white',
                fg='#333333'
            ).pack(anchor='w', pady=(0, 5))
            
            # Items table - compact
            items_frame = tk.Frame(details_frame, bg='white')
            items_frame.pack(fill='both', expand=True)
            
            scrollbar = tk.Scrollbar(items_frame)
            scrollbar.pack(side='right', fill='y')
            
            columns = ('Product', 'Qty', 'Price', 'Total', 'Profit')
            items_tree = ttk.Treeview(
                items_frame,
                columns=columns,
                show='headings',
                yscrollcommand=scrollbar.set,
                height=8
            )
            scrollbar.config(command=items_tree.yview)
            
            items_tree.heading('Product', text='Product')
            items_tree.heading('Qty', text='Qty')
            items_tree.heading('Price', text='Price')
            items_tree.heading('Total', text='Total')
            items_tree.heading('Profit', text='Profit')
            
            items_tree.column('Product', width=220)
            items_tree.column('Qty', width=50, anchor='center')
            items_tree.column('Price', width=70, anchor='e')
            items_tree.column('Total', width=80, anchor='e')
            items_tree.column('Profit', width=80, anchor='e')
            
            # Configure zebra striping
            items_tree.tag_configure('oddrow', background='white')
            items_tree.tag_configure('evenrow', background='#F5F5F5')
            
            for idx, item in enumerate(sale.items):
                line_profit = item.get_line_profit()
                row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                
                items_tree.insert('', 'end', values=(
                    item.product_name,
                    item.quantity,
                    f"Rs {item.unit_price:.2f}",
                    f"Rs {item.line_total:.2f}",
                    f"Rs {line_profit:.2f}"
                ), tags=(row_tag,))
            
            items_tree.pack(fill='both', expand=True)
            
            # Totals section - compact
            totals_frame = tk.Frame(details_frame, bg='#F5F5F5', relief='flat', borderwidth=1)
            totals_frame.pack(fill='x', pady=(10, 0))
            
            total_profit = sale.get_total_profit()
            profit_margin = sale.get_profit_margin()
            
            # Subtotal row
            subtotal_row = tk.Frame(totals_frame, bg='#F5F5F5')
            subtotal_row.pack(fill='x', padx=15, pady=(8, 2))
            tk.Label(subtotal_row, text="Subtotal:", font=('Arial', 9), bg='#F5F5F5', fg='#666666').pack(side='left')
            tk.Label(subtotal_row, text=f"Rs {sale.subtotal:.2f}", font=('Arial', 9), bg='#F5F5F5', fg='#333333').pack(side='right')
            
            # Tax row
            tax_row = tk.Frame(totals_frame, bg='#F5F5F5')
            tax_row.pack(fill='x', padx=15, pady=2)
            tk.Label(tax_row, text="Tax:", font=('Arial', 9), bg='#F5F5F5', fg='#666666').pack(side='left')
            tk.Label(tax_row, text=f"Rs {sale.tax_amount:.2f}", font=('Arial', 9), bg='#F5F5F5', fg='#333333').pack(side='right')
            
            # Separator
            tk.Frame(totals_frame, height=1, bg='#CCCCCC').pack(fill='x', padx=15, pady=5)
            
            # Total row
            total_row = tk.Frame(totals_frame, bg='#F5F5F5')
            total_row.pack(fill='x', padx=15, pady=2)
            tk.Label(total_row, text="TOTAL:", font=('Arial', 11, 'bold'), bg='#F5F5F5', fg='#333333').pack(side='left')
            tk.Label(total_row, text=f"Rs {sale.total:.2f}", font=('Arial', 11, 'bold'), bg='#F5F5F5', fg='#4CAF50').pack(side='right')
            
            # Profit row
            profit_row = tk.Frame(totals_frame, bg='#F5F5F5')
            profit_row.pack(fill='x', padx=15, pady=(5, 2))
            tk.Label(profit_row, text="Profit:", font=('Arial', 10, 'bold'), bg='#F5F5F5', fg='#666666').pack(side='left')
            tk.Label(profit_row, text=f"Rs {total_profit:.2f} ({profit_margin:.1f}%)", font=('Arial', 10, 'bold'), bg='#F5F5F5', fg='#2196F3').pack(side='right')
            
            # Bottom padding
            tk.Frame(totals_frame, bg='#F5F5F5', height=8).pack()
            
            # Close button - Navy Blue
            close_btn = tk.Button(
                dialog,
                text="Close",
                command=dialog.destroy,
                bg='#2C3E50',
                fg='white',
                padx=30,
                pady=6,
                font=('Arial', 9, 'bold'),
                relief='flat',
                cursor='hand2'
            )
            close_btn.pack(pady=(0, 10))
        
        except Exception as e:
            self.logger.error(f"Failed to load transaction details: {e}")
            messagebox.showerror("Error", f"Failed to load transaction details: {e}")
    
    def delete_selected_order(self):
        """Delete the selected order from the database."""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an order to delete")
            return
        
        # Get bill number
        item = self.history_tree.item(selection[0])
        bill_number = item['values'][0]
        revenue = item['values'][6]
        
        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete order {bill_number}?\n\n"
            f"Revenue: {revenue}\n\n"
            "⚠️ WARNING: This action cannot be undone!\n"
            "The order will be permanently removed from the database."
        )
        
        if not confirm:
            return
        
        try:
            # Get the sale to delete
            sale = self.reporting_service.get_transaction_details(bill_number)
            
            if sale is None:
                messagebox.showerror("Error", f"Order {bill_number} not found")
                return
            
            # Delete the sale using the repository
            from src.database.sale_repository import SaleRepository
            sale_repo = SaleRepository(self.reporting_service.db_manager)
            
            success = sale_repo.delete(sale.sale_id)
            
            if success:
                self.logger.info(f"Order {bill_number} deleted by admin")
                messagebox.showinfo("Success", f"Order {bill_number} has been deleted successfully")
                
                # Refresh the report
                self.generate_custom_report()
            else:
                messagebox.showerror("Error", f"Failed to delete order {bill_number}")
        
        except Exception as e:
            self.logger.error(f"Failed to delete order: {e}")
            messagebox.showerror("Error", f"Failed to delete order: {e}")
    
    def clear_all_history(self):
        """Clear all order history from the database."""
        # First confirmation
        confirm1 = messagebox.askyesno(
            "⚠️ DANGER: Clear All History",
            "Are you ABSOLUTELY SURE you want to delete ALL order history?\n\n"
            "This will permanently delete:\n"
            "• All sales records\n"
            "• All transaction history\n"
            "• All revenue data\n\n"
            "⚠️ THIS ACTION CANNOT BE UNDONE!\n\n"
            "Do you want to continue?"
        )
        
        if not confirm1:
            return
        
        # Second confirmation with typing requirement
        from tkinter import simpledialog
        
        typed_confirmation = simpledialog.askstring(
            "Final Confirmation",
            "To confirm deletion of ALL order history,\n"
            "please type: DELETE ALL\n\n"
            "(This is case-sensitive)",
            parent=self.parent
        )
        
        if typed_confirmation != "DELETE ALL":
            messagebox.showinfo("Cancelled", "Deletion cancelled. History preserved.")
            return
        
        try:
            # Delete all sales using the repository
            from src.database.sale_repository import SaleRepository
            sale_repo = SaleRepository(self.reporting_service.db_manager)
            
            count = sale_repo.delete_all()
            
            self.logger.warning(f"ALL order history cleared by admin - {count} orders deleted")
            
            messagebox.showinfo(
                "History Cleared",
                f"All order history has been deleted.\n\n"
                f"{count} orders were permanently removed from the database."
            )
            
            # Refresh the report
            self.generate_custom_report()
        
        except Exception as e:
            self.logger.error(f"Failed to clear history: {e}")
            messagebox.showerror("Error", f"Failed to clear history: {e}")
    
    def show_product_performance(self):
        """Show product performance analytics dialog."""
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
            
            # Get product performance data
            performance = self.reporting_service.get_product_performance(from_datetime, to_datetime, limit=10)
            
            # Create performance dialog
            dialog = tk.Toplevel(self.parent)
            dialog.title(f"Product Performance Analysis - {from_date} to {to_date}")
            dialog.transient(self.parent)
            
            # Calculate 80% of screen size
            screen_width = dialog.winfo_screenwidth()
            screen_height = dialog.winfo_screenheight()
            window_width = int(screen_width * 0.8)
            window_height = int(screen_height * 0.8)
            
            # Center the window
            x = (screen_width - window_width) // 2
            y = (screen_height - window_height) // 2
            dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
            
            # Header
            header_frame = tk.Frame(dialog, bg='#FF9800', height=60)
            header_frame.pack(fill='x')
            header_frame.pack_propagate(False)
            
            tk.Label(
                header_frame,
                text="📊 Product Performance Analysis",
                font=('Arial', 16, 'bold'),
                bg='#FF9800',
                fg='white'
            ).pack(side='left', padx=20, pady=15)
            
            tk.Label(
                header_frame,
                text=f"{from_date} to {to_date}",
                font=('Arial', 11),
                bg='#FF9800',
                fg='white'
            ).pack(side='right', padx=20, pady=15)
            
            # Main content with notebook for tabs
            content_frame = tk.Frame(dialog)
            content_frame.pack(fill='both', expand=True, padx=10, pady=10)
            
            notebook = ttk.Notebook(content_frame)
            notebook.pack(fill='both', expand=True)
            
            # Tab 1: Best Sellers by Quantity
            best_qty_frame = tk.Frame(notebook)
            notebook.add(best_qty_frame, text='🏆 Best Sellers (Quantity)')
            self._create_performance_table(
                best_qty_frame,
                "Top 10 Products by Quantity Sold",
                performance['best_by_quantity'],
                "#4CAF50"
            )
            
            # Tab 2: Worst Sellers by Quantity
            worst_qty_frame = tk.Frame(notebook)
            notebook.add(worst_qty_frame, text='📉 Slow Movers (Quantity)')
            self._create_performance_table(
                worst_qty_frame,
                "Bottom 10 Products by Quantity Sold",
                performance['worst_by_quantity'],
                "#f44336"
            )
            
            # Tab 3: Best Sellers by Revenue
            best_rev_frame = tk.Frame(notebook)
            notebook.add(best_rev_frame, text='💰 Best Sellers (Revenue)')
            self._create_performance_table(
                best_rev_frame,
                "Top 10 Products by Revenue Generated",
                performance['best_by_revenue'],
                "#2196F3"
            )
            
            # Tab 4: Worst Sellers by Revenue
            worst_rev_frame = tk.Frame(notebook)
            notebook.add(worst_rev_frame, text='💸 Slow Movers (Revenue)')
            self._create_performance_table(
                worst_rev_frame,
                "Bottom 10 Products by Revenue Generated",
                performance['worst_by_revenue'],
                "#FF5722"
            )
            
            # Close button
            close_btn = tk.Button(
                dialog,
                text="Close",
                command=dialog.destroy,
                bg='#757575',
                fg='white',
                font=('Arial', 10),
                padx=20,
                pady=8
            )
            close_btn.pack(pady=10)
            
            self.logger.info(f"Product performance analysis displayed for {from_date} to {to_date}")
        
        except Exception as e:
            self.logger.error(f"Failed to show product performance: {e}")
            messagebox.showerror("Error", f"Failed to show product performance: {e}")
    
    def _create_performance_table(self, parent, title, data, title_color):
        """Create a performance table with data.
        
        Args:
            parent: Parent frame
            title: Table title
            data: List of tuples (product_name, quantity, revenue, profit)
            title_color: Color for the title
        """
        # Title
        title_label = tk.Label(
            parent,
            text=title,
            font=('Arial', 13, 'bold'),
            fg=title_color
        )
        title_label.pack(pady=(10, 5))
        
        # Check if data is empty
        if not data:
            tk.Label(
                parent,
                text="No data available for this period",
                font=('Arial', 11),
                fg='gray'
            ).pack(pady=50)
            return
        
        # Table frame
        table_frame = tk.Frame(parent)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview
        columns = ('Rank', 'Product', 'Quantity', 'Revenue', 'Profit', 'Margin %')
        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=tree.yview)
        
        # Configure columns
        tree.heading('Rank', text='Rank')
        tree.heading('Product', text='Product Name')
        tree.heading('Quantity', text='Quantity Sold')
        tree.heading('Revenue', text='Revenue')
        tree.heading('Profit', text='Profit')
        tree.heading('Margin %', text='Margin %')
        
        tree.column('Rank', width=50, anchor='center')
        tree.column('Product', width=200)
        tree.column('Quantity', width=100, anchor='center')
        tree.column('Revenue', width=120, anchor='e')
        tree.column('Profit', width=120, anchor='e')
        tree.column('Margin %', width=100, anchor='center')
        
        # Insert data
        for rank, (product_name, quantity, revenue, profit) in enumerate(data, 1):
            margin = (profit / revenue * 100) if revenue > 0 else 0
            
            tree.insert('', 'end', values=(
                rank,
                product_name,
                f"{quantity:,}",
                f"Rs {revenue:,.2f}",
                f"Rs {profit:,.2f}",
                f"{margin:.1f}%"
            ))
        
        tree.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Summary at bottom
        if data:
            total_qty = sum(item[1] for item in data)
            total_rev = sum(item[2] for item in data)
            total_profit = sum(item[3] for item in data)
            avg_margin = (total_profit / total_rev * 100) if total_rev > 0 else 0
            
            summary_frame = tk.Frame(parent, relief='sunken', borderwidth=2, bg='#f5f5f5')
            summary_frame.pack(fill='x', padx=10, pady=(5, 10))
            
            summary_text = (
                f"Total: {total_qty:,} units  |  "
                f"Revenue: Rs {total_rev:,.2f}  |  "
                f"Profit: Rs {total_profit:,.2f}  |  "
                f"Avg Margin: {avg_margin:.1f}%"
            )
            
            tk.Label(
                summary_frame,
                text=summary_text,
                font=('Arial', 10, 'bold'),
                bg='#f5f5f5',
                fg='#333'
            ).pack(pady=8)

    
    def show_credit_sales_report(self):
        """Show detailed credit sales report dialog."""
        try:
            from_date = self.from_date.get_date()
            to_date = self.to_date.get_date()
            
            start_datetime = datetime.combine(from_date, datetime.min.time())
            end_datetime = datetime.combine(to_date, datetime.max.time())
            
            # Get credit sales report
            report = self.reporting_service.get_credit_sales_report(start_datetime, end_datetime)
            
            # Create dialog - more compact
            dialog = tk.Toplevel(self.parent)
            dialog.title(f"Credit Sales Report")
            dialog.geometry("650x550")
            dialog.transient(self.parent)
            dialog.resizable(False, False)
            
            # Main frame with reduced padding
            main_frame = tk.Frame(dialog, padx=15, pady=15, bg='white')
            main_frame.pack(fill='both', expand=True)
            
            # Compact header
            header_frame = tk.Frame(main_frame, bg='#009688', height=50)
            header_frame.pack(fill='x', pady=(0, 12))
            header_frame.pack_propagate(False)
            
            tk.Label(
                header_frame,
                text="Credit Sales & Due Payments",
                font=('Arial', 13, 'bold'),
                bg='#009688',
                fg='white'
            ).pack(side='left', padx=15, pady=12)
            
            tk.Label(
                header_frame,
                text=f"{from_date.strftime('%d-%b-%Y')} to {to_date.strftime('%d-%b-%Y')}",
                font=('Arial', 9),
                bg='#009688',
                fg='white'
            ).pack(side='right', padx=15, pady=12)
            
            # Compact summary metrics in grid
            metrics_frame = tk.Frame(main_frame, bg='#F5F5F5', relief='flat')
            metrics_frame.pack(fill='x', pady=(0, 12))
            
            metrics_inner = tk.Frame(metrics_frame, bg='#F5F5F5')
            metrics_inner.pack(fill='x', padx=12, pady=10)
            
            # Row 1: Credit Sales and Payments
            row1 = tk.Frame(metrics_inner, bg='#F5F5F5')
            row1.pack(fill='x', pady=2)
            
            # Credit Sales
            credit_frame = tk.Frame(row1, bg='#FFF3E0', relief='flat')
            credit_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
            
            tk.Label(
                credit_frame,
                text="Credit Sales",
                font=('Arial', 8),
                bg='#FFF3E0',
                fg='#666666'
            ).pack(pady=(6, 0))
            
            tk.Label(
                credit_frame,
                text=f"Rs {report['total_credit_sales']:.2f}",
                font=('Arial', 12, 'bold'),
                bg='#FFF3E0',
                fg='#FF9800'
            ).pack(pady=(0, 6))
            
            # Payments Received
            payment_frame = tk.Frame(row1, bg='#E8F5E9', relief='flat')
            payment_frame.pack(side='left', fill='both', expand=True, padx=(5, 0))
            
            tk.Label(
                payment_frame,
                text="Payments Received",
                font=('Arial', 8),
                bg='#E8F5E9',
                fg='#666666'
            ).pack(pady=(6, 0))
            
            tk.Label(
                payment_frame,
                text=f"Rs {report['total_payments_received']:.2f}",
                font=('Arial', 12, 'bold'),
                bg='#E8F5E9',
                fg='#4CAF50'
            ).pack(pady=(0, 6))
            
            # Row 2: Outstanding Balance (prominent)
            row2 = tk.Frame(metrics_inner, bg='#F5F5F5')
            row2.pack(fill='x', pady=(8, 2))
            
            outstanding_frame = tk.Frame(row2, bg='#FFEBEE', relief='flat')
            outstanding_frame.pack(fill='x')
            
            tk.Label(
                outstanding_frame,
                text="CURRENT DUE BALANCE",
                font=('Arial', 9, 'bold'),
                bg='#FFEBEE',
                fg='#C62828'
            ).pack(pady=(8, 2))
            
            tk.Label(
                outstanding_frame,
                text=f"Rs {report['current_outstanding']:.2f}",
                font=('Arial', 16, 'bold'),
                bg='#FFEBEE',
                fg='#D32F2F'
            ).pack(pady=(0, 8))
            
            # Row 3: Stats in compact format
            row3 = tk.Frame(metrics_inner, bg='#F5F5F5')
            row3.pack(fill='x', pady=(8, 0))
            
            stats_text = f"👥 {report['num_customers_with_balance']} Customers  •  📋 {report['credit_sales_count']} Sales  •  💰 {report['payment_count']} Payments"
            tk.Label(
                row3,
                text=stats_text,
                font=('Arial', 9),
                bg='#F5F5F5',
                fg='#666666'
            ).pack()
            
            # Customers table - compact
            customers_label = tk.Label(
                main_frame,
                text="Customers with Due Balance",
                font=('Arial', 10, 'bold'),
                bg='white',
                fg='#333333'
            )
            customers_label.pack(anchor='w', pady=(0, 5))
            
            # Table frame
            table_frame = tk.Frame(main_frame, relief='solid', borderwidth=1)
            table_frame.pack(fill='both', expand=True)
            
            # Scrollbar
            scrollbar = tk.Scrollbar(table_frame)
            scrollbar.pack(side='right', fill='y')
            
            # Treeview with compact styling
            columns = ('Name', 'Phone', 'Received', 'Pending')
            customers_tree = ttk.Treeview(
                table_frame,
                columns=columns,
                show='headings',
                yscrollcommand=scrollbar.set,
                height=10
            )
            scrollbar.config(command=customers_tree.yview)
            
            customers_tree.heading('Name', text='Customer Name')
            customers_tree.heading('Phone', text='Phone')
            customers_tree.heading('Received', text='Received')
            customers_tree.heading('Pending', text='Pending')
            
            customers_tree.column('Name', width=220)
            customers_tree.column('Phone', width=120)
            customers_tree.column('Received', width=120, anchor='e')
            customers_tree.column('Pending', width=120, anchor='e')
            
            # Add customers with received and pending amounts
            for customer in report['customers_with_balance']:
                # Get customer's payment history to calculate received amount
                try:
                    # Get all payments for this customer
                    payments = self.reporting_service.customer_service.customer_repository.get_payments_by_customer(customer.customer_id)
                    total_received = sum(p.amount_paid for p in payments)
                    pending = customer.total_balance_due
                    
                    customers_tree.insert(
                        '',
                        'end',
                        values=(
                            customer.name,
                            customer.phone,
                            f"Rs {total_received:.2f}",
                            f"Rs {pending:.2f}"
                        )
                    )
                except Exception as e:
                    # Fallback if payment history unavailable
                    customers_tree.insert(
                        '',
                        'end',
                        values=(
                            customer.name,
                            customer.phone,
                            "Rs 0.00",
                            f"Rs {customer.total_balance_due:.2f}"
                        )
                    )
            
            customers_tree.pack(fill='both', expand=True)
            
            # Compact close button
            close_btn = tk.Button(
                main_frame,
                text="Close",
                command=dialog.destroy,
                bg='#757575',
                fg='white',
                font=('Arial', 9),
                padx=20,
                pady=6,
                cursor='hand2',
                relief='flat'
            )
            close_btn.pack(pady=(10, 0))
            
            # Center dialog
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (650 // 2)
            y = (dialog.winfo_screenheight() // 2) - (550 // 2)
            dialog.geometry(f"650x550+{x}+{y}")
            
        except Exception as e:
            self.logger.error(f"Failed to generate credit sales report: {e}")
            messagebox.showerror("Error", f"Failed to generate credit sales report: {e}")
    

    
    def export_itemized_data(self):
        """Export detailed itemized sales data to Excel file with professional formatting"""
        try:
            # Check if openpyxl is available
            try:
                from openpyxl import Workbook
                from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
                from openpyxl.utils import get_column_letter
            except ImportError:
                messagebox.showerror(
                    "Missing Dependency",
                    "Excel export requires 'openpyxl' library.\n\n"
                    "Please install it using:\npip install openpyxl"
                )
                return
            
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
            
            # Get sale-level summary data (one row per bill)
            sales_data = self.reporting_service.get_sales_summary_data(from_datetime, to_datetime)
            
            if not sales_data:
                messagebox.showinfo("No Data", "No sales data found for the selected date range")
                return
            
            # Ask user where to save the file
            from tkinter import filedialog
            
            default_filename = f"Sales_Report_{from_date.strftime('%Y%m%d')}_to_{to_date.strftime('%Y%m%d')}.xlsx"
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=default_filename,
                title="Save Sales Report"
            )
            
            if not file_path:
                return  # User cancelled
            
            # Create workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Sales Report"
            
            # Define styles
            header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
            header_font = Font(color="FFFFFF", bold=True, size=11)
            
            metadata_fill = PatternFill(start_color="ECF0F1", end_color="ECF0F1", fill_type="solid")
            metadata_font = Font(bold=True, size=10)
            
            column_header_fill = PatternFill(start_color="34495E", end_color="34495E", fill_type="solid")
            column_header_font = Font(color="FFFFFF", bold=True, size=10)
            
            summary_fill = PatternFill(start_color="F39C12", end_color="F39C12", fill_type="solid")
            summary_font = Font(color="FFFFFF", bold=True, size=11)
            
            total_fill = PatternFill(start_color="27AE60", end_color="27AE60", fill_type="solid")
            total_font = Font(color="FFFFFF", bold=True, size=12)
            
            border = Border(
                left=Side(style='thin', color='000000'),
                right=Side(style='thin', color='000000'),
                top=Side(style='thin', color='000000'),
                bottom=Side(style='thin', color='000000')
            )
            
            center_align = Alignment(horizontal='center', vertical='center')
            right_align = Alignment(horizontal='right', vertical='center')
            
            # Row counter
            current_row = 1
            
            # === REPORT HEADER ===
            ws.merge_cells(f'A{current_row}:O{current_row}')
            cell = ws[f'A{current_row}']
            cell.value = "SALES REPORT"
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_align
            ws.row_dimensions[current_row].height = 25
            current_row += 1
            
            # === METADATA SECTION ===
            ws.merge_cells(f'A{current_row}:B{current_row}')
            cell = ws[f'A{current_row}']
            cell.value = "Report Period:"
            cell.fill = metadata_fill
            cell.font = metadata_font
            cell.alignment = Alignment(horizontal='right', vertical='center')
            
            ws.merge_cells(f'C{current_row}:E{current_row}')
            cell = ws[f'C{current_row}']
            cell.value = f"{from_date.strftime('%Y-%m-%d')} to {to_date.strftime('%Y-%m-%d')}"
            cell.fill = metadata_fill
            cell.alignment = Alignment(horizontal='left', vertical='center')
            current_row += 1
            
            ws.merge_cells(f'A{current_row}:B{current_row}')
            cell = ws[f'A{current_row}']
            cell.value = "Generated On:"
            cell.fill = metadata_fill
            cell.font = metadata_font
            cell.alignment = Alignment(horizontal='right', vertical='center')
            
            ws.merge_cells(f'C{current_row}:E{current_row}')
            cell = ws[f'C{current_row}']
            cell.value = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cell.fill = metadata_fill
            cell.alignment = Alignment(horizontal='left', vertical='center')
            current_row += 2  # Add blank row
            
            # === COLUMN HEADERS ===
            headers = [
                'Bill Number', 'Date', 'Time', 'Customer', 'Payment Type', 
                'Payment Status', 'Total Items', 'Total Qty', 'Total Cost', 'Total Revenue', 
                'Total Profit', 'Margin %', 'Amount Paid', 'Amount Due', 'Cashier'
            ]
            
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=current_row, column=col_num)
                cell.value = header
                cell.fill = column_header_fill
                cell.font = column_header_font
                cell.alignment = center_align
                cell.border = border
            
            ws.row_dimensions[current_row].height = 20
            current_row += 1
            
            # === DATA ROWS ===
            data_start_row = current_row
            
            # Track totals
            total_items = 0
            total_quantity = 0
            total_cost = 0
            total_revenue = 0
            total_profit = 0
            total_paid = 0
            total_due = 0
            
            for sale in sales_data:
                ws.cell(row=current_row, column=1, value=sale['bill_number']).alignment = center_align
                ws.cell(row=current_row, column=2, value=sale['sale_date']).alignment = center_align
                ws.cell(row=current_row, column=3, value=sale['sale_time']).alignment = center_align
                ws.cell(row=current_row, column=4, value=sale['customer_name'])
                ws.cell(row=current_row, column=5, value=sale['payment_type']).alignment = center_align
                ws.cell(row=current_row, column=6, value=sale['payment_status']).alignment = center_align
                ws.cell(row=current_row, column=7, value=sale['total_items']).alignment = center_align
                ws.cell(row=current_row, column=8, value=sale['total_quantity']).alignment = center_align
                ws.cell(row=current_row, column=9, value=float(sale['total_cost'])).number_format = 'Rs #,##0.00'
                ws.cell(row=current_row, column=9).alignment = right_align
                ws.cell(row=current_row, column=10, value=float(sale['total_revenue'])).number_format = 'Rs #,##0.00'
                ws.cell(row=current_row, column=10).alignment = right_align
                ws.cell(row=current_row, column=11, value=float(sale['total_profit'])).number_format = 'Rs #,##0.00'
                ws.cell(row=current_row, column=11).alignment = right_align
                ws.cell(row=current_row, column=12, value=float(sale['profit_margin'])/100).number_format = '0.00%'
                ws.cell(row=current_row, column=12).alignment = center_align
                ws.cell(row=current_row, column=13, value=float(sale['amount_paid'])).number_format = 'Rs #,##0.00'
                ws.cell(row=current_row, column=13).alignment = right_align
                ws.cell(row=current_row, column=14, value=float(sale['amount_due'])).number_format = 'Rs #,##0.00'
                ws.cell(row=current_row, column=14).alignment = right_align
                ws.cell(row=current_row, column=15, value=sale['cashier_id']).alignment = center_align
                
                # Add borders to all cells
                for col in range(1, 16):
                    ws.cell(row=current_row, column=col).border = border
                
                # Accumulate totals
                total_items += sale['total_items']
                total_quantity += sale['total_quantity']
                total_cost += sale['total_cost']
                total_revenue += sale['total_revenue']
                total_profit += sale['total_profit']
                total_paid += sale['amount_paid']
                total_due += sale['amount_due']
                
                current_row += 1
            
            # === GRAND TOTALS ROW ===
            current_row += 1
            
            ws.merge_cells(f'A{current_row}:F{current_row}')
            cell = ws[f'A{current_row}']
            cell.value = "GRAND TOTALS"
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = center_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=7)
            cell.value = total_items
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = center_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=8)
            cell.value = total_quantity
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = center_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=9)
            cell.value = total_cost
            cell.number_format = 'Rs #,##0.00'
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = right_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=10)
            cell.value = total_revenue
            cell.number_format = 'Rs #,##0.00'
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = right_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=11)
            cell.value = total_profit
            cell.number_format = 'Rs #,##0.00'
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = right_align
            cell.border = border
            
            # Average margin
            avg_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
            cell = ws.cell(row=current_row, column=12)
            cell.value = avg_margin / 100
            cell.number_format = '0.00%'
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = center_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=13)
            cell.value = total_paid
            cell.number_format = 'Rs #,##0.00'
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = right_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=14)
            cell.value = total_due
            cell.number_format = 'Rs #,##0.00'
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = right_align
            cell.border = border
            
            cell = ws.cell(row=current_row, column=15)
            cell.fill = total_fill
            cell.border = border
            
            ws.row_dimensions[current_row].height = 25
            current_row += 2
            
            # === SUMMARY STATISTICS ===
            ws.merge_cells(f'A{current_row}:E{current_row}')
            cell = ws[f'A{current_row}']
            cell.value = "SUMMARY STATISTICS"
            cell.fill = summary_fill
            cell.font = summary_font
            cell.alignment = center_align
            ws.row_dimensions[current_row].height = 22
            current_row += 1
            
            # Calculate unique bills
            unique_bills = len(sales_data)
            
            summary_data = [
                ("Total Transactions:", unique_bills),
                ("Total Items Sold:", total_items),
                ("Total Quantity:", total_quantity),
                ("Total Revenue:", f"Rs {total_revenue:,.2f}"),
                ("Total Cost:", f"Rs {total_cost:,.2f}"),
                ("Total Profit:", f"Rs {total_profit:,.2f}"),
                ("Average Profit Margin:", f"{avg_margin:.2f}%"),
                ("Total Amount Paid:", f"Rs {total_paid:,.2f}"),
                ("Total Amount Due:", f"Rs {total_due:,.2f}"),
            ]
            
            for label, value in summary_data:
                ws.merge_cells(f'A{current_row}:C{current_row}')
                cell = ws[f'A{current_row}']
                cell.value = label
                cell.font = Font(bold=True, size=10)
                cell.alignment = Alignment(horizontal='right', vertical='center')
                
                ws.merge_cells(f'D{current_row}:E{current_row}')
                cell = ws[f'D{current_row}']
                cell.value = value
                cell.font = Font(size=10)
                cell.alignment = Alignment(horizontal='left', vertical='center')
                current_row += 1
            
            # === ADJUST COLUMN WIDTHS ===
            column_widths = {
                'A': 15,  # Bill Number
                'B': 12,  # Date
                'C': 10,  # Time
                'D': 20,  # Customer
                'E': 15,  # Payment Type
                'F': 15,  # Payment Status
                'G': 12,  # Total Items
                'H': 10,  # Total Qty
                'I': 14,  # Total Cost
                'J': 14,  # Total Revenue
                'K': 14,  # Total Profit
                'L': 12,  # Margin %
                'M': 14,  # Amount Paid
                'N': 14,  # Amount Due
                'O': 12   # Cashier
            }
            
            for col, width in column_widths.items():
                ws.column_dimensions[col].width = width
            
            # Save workbook
            wb.save(file_path)
            
            self.logger.info(f"Sales summary report exported: {len(sales_data)} transactions, Rs {total_revenue:.2f} revenue")
            
            messagebox.showinfo(
                "Export Successful",
                f"Sales summary report exported successfully!\n\n"
                f"File: {file_path}\n\n"
                f"Summary:\n"
                f"• Total Transactions: {unique_bills:,}\n"
                f"• Total Items: {total_items:,}\n"
                f"• Total Revenue: Rs {total_revenue:,.2f}\n"
                f"• Total Profit: Rs {total_profit:,.2f}\n"
                f"• Profit Margin: {avg_margin:.2f}%"
            )
        
        except Exception as e:
            self.logger.error(f"Failed to export sales summary: {e}")
            messagebox.showerror("Export Failed", f"Failed to export sales summary:\n{str(e)}")
