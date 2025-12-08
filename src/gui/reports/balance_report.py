import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime

class BalanceReport(ctk.CTkToplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("📦 Отчет по остаткам товаров")
        self.geometry("1200x700")
        self.center_window()
        self.grab_set()
        self.transient(parent)
        self.create_widgets()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"1200x700+{x}+{y}")
    
    def create_widgets(self):
        # Основной фрейм
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text="📦 Остатки товаров на складах",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Фрейм фильтров
        filter_frame = ctk.CTkFrame(main_frame)
        filter_frame.pack(fill="x", pady=10)
        
        # Фильтры
        filters_row = ctk.CTkFrame(filter_frame)
        filters_row.pack(fill="x", pady=5)
        
        # Фильтр по складу
        ctk.CTkLabel(filters_row, text="Склад:", font=("Arial", 12)).pack(side="left", padx=5)
        self.warehouse_combo = ctk.CTkComboBox(
            filters_row, 
            values=["Все склады"],
            width=200,
            state="readonly"
        )
        self.warehouse_combo.pack(side="left", padx=5)
        self.warehouse_combo.set("Все склады")
        
        # Фильтр по товару
        ctk.CTkLabel(filters_row, text="Товар:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.product_combo = ctk.CTkComboBox(
            filters_row, 
            values=["Все товары"],
            width=200,
            state="readonly"
        )
        self.product_combo.pack(side="left", padx=5)
        self.product_combo.set("Все товары")
        
        # Фильтр по минимальному остатку
        ctk.CTkLabel(filters_row, text="Мин. остаток:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.min_balance_entry = ctk.CTkEntry(filters_row, width=100, placeholder_text="0")
        self.min_balance_entry.pack(side="left", padx=5)
        
        # Сортировка
        ctk.CTkLabel(filters_row, text="Сортировка:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.sort_combo = ctk.CTkComboBox(
            filters_row, 
            values=["Склад А-Я", "Склад Я-А", "Товар А-Я", "Товар Я-А", "Остаток ↑", "Остаток ↓"],
            width=150,
            state="readonly"
        )
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.set("Склад А-Я")
        
        # Кнопки управления
        buttons_frame = ctk.CTkFrame(filter_frame)
        buttons_frame.pack(fill="x", pady=10)
        ctk.CTkButton(
            buttons_frame,
            text="📊 Сформировать отчет",
            command=self.generate_report,
            fg_color="#27AE60",
            font=("Arial", 14, "bold"),
            height=40
        ).pack(side="right", padx=5)
        
        # Загружаем данные для фильтров
        self.load_filter_data()
        
        # Фрейм результатов
        self.results_frame = ctk.CTkFrame(main_frame)
        self.results_frame.pack(fill="both", expand=True, pady=10)
        
        # Начальное сообщение
        self.show_initial_message()
    
    def show_initial_message(self):
        """Показывает начальное сообщение"""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        message_label = ctk.CTkLabel(
            self.results_frame,
            text="Нажмите 'Сформировать отчет' для генерации отчета",
            font=("Arial", 16),
            text_color="#666666"
        )
        message_label.pack(expand=True, pady=50)
    
    def load_filter_data(self):
        """Загружает данные для фильтров"""
        try:
            # Загружаем склады
            warehouses = self.db.execute_query("SELECT name FROM warehouses ORDER BY name")
            if warehouses:
                warehouse_list = ["Все склады"] + [w[0] for w in warehouses]
                self.warehouse_combo.configure(values=warehouse_list)
            
            # Загружаем товары
            products = self.db.execute_query("SELECT product_name FROM products ORDER BY product_name")
            if products:
                product_list = ["Все товары"] + [p[0] for p in products]
                self.product_combo.configure(values=product_list)
                
        except Exception as e:
            print(f"Ошибка загрузки фильтров: {e}")
    
    def generate_report(self):
        """Генерирует отчет по остаткам"""
        try:
            # Получаем параметры фильтрации
            warehouse = self.warehouse_combo.get()
            product = self.product_combo.get()
            min_balance = self.min_balance_entry.get().strip()
            sort_by = self.sort_combo.get()
            
            # Строим базовый запрос
            query = """
            SELECT 
                w.name as склад,
                p.product_name as товар,
                p.unit as единица_измерения,
                COALESCE(bs.balance, 0) as остаток
            FROM products p
            CROSS JOIN warehouses w
            LEFT JOIN balance_stock bs ON bs.product_id = p.product_id AND bs.warehouse_id = w.warehouse_id
            WHERE 1=1
            """
            
            # Применяем фильтры
            if warehouse and warehouse != "Все склады":
                query += f" AND w.name = '{warehouse}'"
            
            if product and product != "Все товары":
                query += f" AND p.product_name = '{product}'"
            
            if min_balance and min_balance.isdigit():
                query += f" AND COALESCE(bs.balance, 0) >= {int(min_balance)}"
            
            # Применяем сортировку
            sort_map = {
                "Склад А-Я": "w.name ASC, p.product_name ASC",
                "Склад Я-А": "w.name DESC, p.product_name ASC", 
                "Товар А-Я": "p.product_name ASC, w.name ASC",
                "Товар Я-А": "p.product_name DESC, w.name ASC",
                "Остаток ↑": "остаток ASC, w.name ASC, p.product_name ASC",
                "Остаток ↓": "остаток DESC, w.name ASC, p.product_name ASC"
            }
            query += f" ORDER BY {sort_map[sort_by]}"
            
            # Выполняем запрос
            result = self.db.execute_query(query)
            
            if not result:
                messagebox.showinfo("Информация", "Нет данных для отображения")
                return
            
            # Очищаем предыдущие результаты
            for widget in self.results_frame.winfo_children():
                widget.destroy()
            
            # Создаем таблицу
            columns = ["Склад", "Товар", "Единица измерения", "Остаток"]
            tree = self.create_table(self.results_frame, columns)
            
            # Заполняем данными
            total_items = 0
            total_balance = 0
            
            for row in result:
                display_row = list(row)
                # Форматируем остаток
                if display_row[3] is not None:
                    display_row[3] = f"{display_row[3]:,}".replace(",", " ")
                    total_balance += row[3]
                    total_items += 1
                else:
                    display_row[3] = "0"
                
                tree.insert("", "end", values=display_row)
            
            # Добавляем итоги
            totals = ["ИТОГО:", f"{total_items} товаров", "", f"{total_balance:,}".replace(",", " ")]
            self.add_totals_row(tree, totals)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сформировать отчет: {str(e)}")
    
    def create_table(self, parent, columns):
        """Создает таблицу для отображения результатов"""
        table_frame = ctk.CTkFrame(parent)
        table_frame.pack(fill="both", expand=True, pady=10)
        
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        # Настраиваем колонки
        for col in columns:
            tree.heading(col, text=col)
            if col == "Остаток":
                tree.column(col, width=100)
            else:
                tree.column(col, width=200)
        
        # Прокрутка
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        
        return tree
    
    def add_totals_row(self, tree, totals_data):
        """Добавляет строку с итогами"""
        tree.insert("", "end", values=totals_data, tags=("total",))
        tree.tag_configure("total", background="#b602c9", font=("Arial", 10, "bold"))