import customtkinter as ctk
from .table_view import TableView
from .invoice_form import InvoiceForm
from .reports.profit_report import ProfitReport
from .reports.staff_report import StaffReport
from .reports.balance_report import BalanceReport

class MainApp(ctk.CTk):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.title("🏢 Складской учет - База данных")
        self.geometry("1400x800")
        self.current_frame = None
        
        self.create_widgets()
        self.show_default_view()
    
    def create_widgets(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.create_sidebar()
        
        # Основная область контента
        self.content_frame = ctk.CTkFrame(self, corner_radius=0)
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
    
    def create_sidebar(self):
        # Фрейм для бокового меню
        sidebar_frame = ctk.CTkFrame(self, corner_radius=0, width=250)
        sidebar_frame.grid(row=0, column=0, sticky="nsew")
        sidebar_frame.grid_rowconfigure(100, weight=1)
        
        # Заголовок меню
        title_label = ctk.CTkLabel(
            sidebar_frame, 
            text="🏢 Складской учет",
            font=("Arial", 20, "bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        separator = ctk.CTkFrame(sidebar_frame, height=2)
        separator.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        
        tables_label = ctk.CTkLabel(
            sidebar_frame,
            text="ТАБЛИЦЫ",
            font=("Arial", 14, "bold"),
            text_color="#888888"
        )
        tables_label.grid(row=2, column=0, padx=20, pady=(10, 5), sticky="w")
        
        # Кнопки таблиц
        table_buttons = [
            ("👥 Сотрудники", self.show_employees),
            ("🏢 Склады", self.show_warehouses),
            ("💼 Должности", self.show_positions),
            ("👨‍💼 Персонал", self.show_staff),
            ("📦 Товары", self.show_products),
            ("📥 Приходные накладные", self.show_income_invoices),
            ("📋 Позиции прихода", self.show_income_items),
            ("📤 Расходные накладные", self.show_outcome_invoices),
            ("📋 Позиции расхода", self.show_outcome_items)
        ]
        
        for i, (text, command) in enumerate(table_buttons):
            btn = ctk.CTkButton(
                sidebar_frame,
                text=text,
                command=command,
                font=("Arial", 13),
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=40,
                corner_radius=0
            )
            btn.grid(row=3+i, column=0, sticky="ew", padx=10, pady=2)
        
        separator_buttons = ctk.CTkFrame(sidebar_frame, height=2)
        separator_buttons.grid(row=12, column=0, padx=10, pady=15, sticky="ew")
    
        
        # Новая приходная накладная
        income_btn = ctk.CTkButton(
            sidebar_frame,
            text="📥 Новая приходная накладная",
            command=self.show_invoice_form,
            font=("Arial", 13, "bold"),
            fg_color="#7436f7",
            hover_color="#9264f5",
            height=45
        )
        income_btn.grid(row=14, column=0, sticky="ew", padx=10, pady=5)
        
        
        # Создать отчеты
        report_btn_1 = ctk.CTkButton(
            sidebar_frame,
            text="💰 Прибыль",
            command=self.show_profit_report,
            font=("Arial", 13),
            fg_color="#f436f7",
            hover_color="#f37ff5",
            height=30
        )
        report_btn_1.grid(row=16, column=0, sticky="ew", padx=10, pady=5)

        report_btn_2 = ctk.CTkButton(
            sidebar_frame,
            text="👀 Остатки",
            command=self.show_balance_report,
            font=("Arial", 13),
            fg_color="#f436f7",
            hover_color="#f37ff5",
            height=30
        )
        report_btn_2.grid(row=17, column=0, sticky="ew", padx=10, pady=5)

        report_btn_3 = ctk.CTkButton(
            sidebar_frame,
            text="⚡ Эффективность сотрудников",
            command=self.show_staff_report,
            font=("Arial", 13),
            fg_color="#f436f7",
            hover_color="#f37ff5",
            height=30
        )
        report_btn_3.grid(row=18, column=0, sticky="ew", padx=10, pady=5)
        
        # Кнопка выхода
        exit_btn = ctk.CTkButton(
            sidebar_frame,
            text="🚪 Выход",
            command=self.quit,
            font=("Arial", 13, "bold"),
            fg_color="#ff2164",
            hover_color="#a1103b",
            height=40
        )
        exit_btn.grid(row=19, column=0, padx=10, pady=5, sticky="ew")
    
    def clear_content(self):
        """Очищает основную область контента"""
        if self.current_frame:
            self.current_frame.destroy()
    
    def show_frame(self, frame_class, *args):
        """Показывает указанный фрейм в основной области"""
        self.clear_content()
        self.current_frame = frame_class(self.content_frame, *args)
        self.current_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
    
    def show_default_view(self):
        self.show_employees()
    
    # Методы для таблиц
    def show_employees(self):
        self.show_frame(TableView, self.db, 'employees')
        self.title("🏢 Складской учет - Сотрудники")
    
    def show_warehouses(self):
        self.show_frame(TableView, self.db, 'warehouses')
        self.title("🏢 Складской учет - Склады")
    
    def show_positions(self):
        self.show_frame(TableView, self.db, 'positions')
        self.title("🏢 Складской учет - Должности")
    
    def show_staff(self):
        self.show_frame(TableView, self.db, 'warehouse_staff')
        self.title("🏢 Складской учет - Персонал")
    
    def show_products(self):
        self.show_frame(TableView, self.db, 'products')
        self.title("🏢 Складской учет - Товары")
    
    def show_income_invoices(self):
        self.show_frame(TableView, self.db, 'income_invoices')
        self.title("🏢 Складской учет - Приходные накладные")
    
    def show_income_items(self):
        self.show_frame(TableView, self.db, 'income_invoice_items')
        self.title("🏢 Складской учет - Позиции прихода")
    
    def show_outcome_invoices(self):
        self.show_frame(TableView, self.db, 'outcome_invoices')
        self.title("🏢 Складской учет - Расходные накладные")
    
    def show_outcome_items(self):
        self.show_frame(TableView, self.db, 'outcome_invoice_items')
        self.title("🏢 Складской учет - Позиции расхода")

    def show_invoice_form(self):
        """Показывает форму для создания приходной накладной"""
        form = InvoiceForm(self, self.db)
        form.wait_window()
    

    def show_profit_report(self):
        """Показывает отчет о прибыли"""
        try:
            report = ProfitReport(self, self.db)
            report.wait_window()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Ошибка", f"Не удалось открыть отчет: {str(e)}")
            print(f"Ошибка при открытии отчета о прибыли: {e}")
    
    def show_staff_report(self):
        """Показывает отчет по эффективности сотрудников"""
        try:
            report = StaffReport(self, self.db)
            report.wait_window()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Ошибка", f"Не удалось открыть отчет: {str(e)}")
            print(f"Ошибка при открытии отчета по сотрудникам: {e}")
    
    def show_balance_report(self):
        """Показывает отчет по остаткам"""
        try:
            report = BalanceReport(self, self.db)
            report.wait_window()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Ошибка", f"Не удалось открыть отчет: {str(e)}")
            print(f"Ошибка при открытии отчета по остаткам: {e}")