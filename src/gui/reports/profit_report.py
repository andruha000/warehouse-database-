import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

class ProfitReport(ctk.CTkToplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("💰 Прибыль по товарам")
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
            text="💰 Анализ прибыли по товарам",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Фрейм фильтров
        filter_frame = ctk.CTkFrame(main_frame)
        filter_frame.pack(fill="x", pady=10)
        
        # Фильтры в одну строку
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
        
        # Сортировка
        ctk.CTkLabel(filters_row, text="Сортировка:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.sort_combo = ctk.CTkComboBox(
            filters_row, 
            values=[
                "По прибыли ↓", 
                "По прибыли ↑", 
                "По выручке ↓", 
                "По выручке ↑",
                "По складу А-Я"
            ],
            width=180,
            state="readonly"
        )
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.set("По прибыли ↓")
        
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
            text="Нажмите 'Сформировать отчет' для анализа прибыли",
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
        """Генерирует отчет по прибыли"""
        try:
            # Получаем параметры фильтрации
            warehouse = self.warehouse_combo.get()
            product = self.product_combo.get()
            sort_by = self.sort_combo.get()
            
            # Используем готовое представление
            query = """
            SELECT 
                склад,
                товар,
                проданное_количество,
                выручка,
                себестоимость,
                прибыль
            FROM profit_report 
            WHERE 1=1
            """
            
            # Применяем фильтры
            if warehouse and warehouse != "Все склады":
                query += f" AND склад = '{warehouse}'"
            
            if product and product != "Все товары":
                query += f" AND товар = '{product}'"
            
            # Применяем сортировку
            sort_map = {
                "По прибыли ↓": "прибыль DESC",
                "По прибыли ↑": "прибыль ASC", 
                "По выручке ↓": "выручка DESC",
                "По выручке ↑": "выручка ASC",
                "По складу А-Я": "склад ASC"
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
            columns = ["Склад", "Товар", "Продано", "Выручка", "Себестоимость", "Прибыль"]
            tree = self.create_table(self.results_frame, columns)
            
            # Заполняем данными
            total_quantity = 0
            total_revenue = 0
            total_cost = 0
            total_profit = 0
            item_count = 0
            
            for row in result:
                display_row = list(row)
                # Форматируем числа
                display_row[2] = f"{row[2]:,}".replace(",", " ")  # Количество
                display_row[3] = f"{row[3]:,.2f} ₽".replace(",", " ")  # Выручка
                display_row[4] = f"{row[4]:,.2f} ₽".replace(",", " ")  # Себестоимость
                display_row[5] = f"{row[5]:,.2f} ₽".replace(",", " ")  # Прибыль
                
                total_quantity += row[2] if row[2] else 0
                total_revenue += row[3] if row[3] else 0
                total_cost += row[4] if row[4] else 0
                total_profit += row[5] if row[5] else 0
                item_count += 1
                
                tree.insert("", "end", values=display_row)
            
            # Добавляем итоги
            totals = [
                "ИТОГО:",
                f"{item_count} товаров",
                f"{total_quantity:,}".replace(",", " "),
                f"{total_revenue:,.2f} ₽".replace(",", " "),
                f"{total_cost:,.2f} ₽".replace(",", " "),
                f"{total_profit:,.2f} ₽".replace(",", " ")
            ]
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
            if col in ["Выручка", "Себестоимость", "Прибыль"]:
                tree.column(col, width=120)
            elif col == "Продано":
                tree.column(col, width=80)
            else:
                tree.column(col, width=150)
        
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