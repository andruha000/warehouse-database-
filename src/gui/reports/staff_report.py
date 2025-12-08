import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

class StaffReport(ctk.CTkToplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("👥 Эффективность сотрудников")
        self.geometry("1300x700")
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
        self.geometry(f"1300x700+{x}+{y}")
    
    def create_widgets(self):
        # Основной фрейм
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text="👥 Анализ эффективности сотрудников",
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
        
        # Фильтр по должности
        ctk.CTkLabel(filters_row, text="Должность:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.position_combo = ctk.CTkComboBox(
            filters_row, 
            values=["Все должности"],
            width=200,
            state="readonly"
        )
        self.position_combo.pack(side="left", padx=5)
        self.position_combo.set("Все должности")
        
        # Сортировка
        ctk.CTkLabel(filters_row, text="Сортировка:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.sort_combo = ctk.CTkComboBox(
            filters_row, 
            values=[
                "По эффективности ↓", 
                "По эффективности ↑", 
                "По выручке ↓", 
                "По выручке ↑",
                "По кол-ву продаж ↓",
                "По зарплате ↓",
                "По ФИО А-Я"
            ],
            width=180,
            state="readonly"
        )
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.set("По эффективности ↓")
        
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
            
            # Загружаем должности
            positions = self.db.execute_query("SELECT position_name FROM positions ORDER BY position_name")
            if positions:
                position_list = ["Все должности"] + [p[0] for p in positions]
                self.position_combo.configure(values=position_list)
                
        except Exception as e:
            print(f"Ошибка загрузки фильтров: {e}")
    
    def generate_report(self):
        """Генерирует отчет по эффективности сотрудников"""
        try:
            # Получаем параметры фильтрации
            warehouse = self.warehouse_combo.get()
            position = self.position_combo.get()
            sort_by = self.sort_combo.get()
            
            # Используем готовое представление
            query = """
            SELECT 
                сотрудник,
                должность, 
                склад,
                зарплата,
                колво_оформленных_продаж,
                общая_выручка,
                эффективность
            FROM employee_efficiency 
            WHERE 1=1
            """
            
            # Применяем фильтры
            if warehouse and warehouse != "Все склады":
                query += f" AND склад = '{warehouse}'"
            
            if position and position != "Все должности":
                query += f" AND должность = '{position}'"
            
            # Применяем сортировку
            sort_map = {
                "По эффективности ↓": "эффективность DESC",
                "По эффективности ↑": "эффективность ASC", 
                "По выручке ↓": "общая_выручка DESC",
                "По выручке ↑": "общая_выручка ASC",
                "По кол-ву продаж ↓": "колво_оформленных_продаж DESC",
                "По зарплате ↓": "зарплата DESC",
                "По ФИО А-Я": "сотрудник ASC"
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
            columns = ["Сотрудник", "Должность", "Склад", "Зарплата", "Продажи", "Выручка", "Эффективность"]
            tree = self.create_table(self.results_frame, columns)

            tree.tag_configure("total", background="#b602c9", font=("Arial", 10, "bold"))
            
            # Заполняем данными
            total_salary = 0
            total_revenue = 0
            total_sales = 0
            employee_count = 0
            efficient_count = 0
            
            for row in result:
                display_row = list(row)
                # Форматируем числа
                display_row[3] = f"{row[3]:,.0f} ₽".replace(",", " ")  # Зарплата
                display_row[4] = f"{row[4]:,}".replace(",", " ")  # Кол-во продаж
                display_row[5] = f"{row[5]:,.0f} ₽".replace(",", " ")  # Выручка
                display_row[6] = f"{row[6]:.2f}"  # Эффективность
                
                total_salary += row[3] if row[3] else 0
                total_revenue += row[5] if row[5] else 0
                total_sales += row[4] if row[4] else 0
                employee_count += 1
                

                tree.insert("", "end", values=display_row)
            
            # Добавляем итоги
            overall_efficiency = total_revenue / total_salary if total_salary > 0 else 0
            efficiency_percent = (efficient_count / employee_count * 100) if employee_count > 0 else 0
            
            totals = [
                f"ИТОГО: {employee_count} сотр.",
                f"Эффективных: {efficient_count} ({efficiency_percent:.1f}%)",
                "",
                f"{total_salary:,.0f} ₽".replace(",", " "),
                f"{total_sales:,}".replace(",", " "),
                f"{total_revenue:,.0f} ₽".replace(",", " "),
                f"{overall_efficiency:.2f}"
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
            if col in ["Зарплата", "Выручка"]:
                tree.column(col, width=120)
            elif col in ["Продажи", "Эффективность"]:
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