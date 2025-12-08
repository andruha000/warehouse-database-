import customtkinter as ctk
from tkinter import messagebox
from .translations import translator

class FilterDialog(ctk.CTkToplevel):
    def __init__(self, parent, db, table_name, columns):
        super().__init__(parent)
        self.db = db
        self.table_name = table_name
        self.columns = columns
        self.conditions = []
        self.sort_column = ""
        self.sort_direction = "ASC"
        
        self.title("🎛️ Фильтры и Сортировка")
        self.geometry("650x600")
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
        self.geometry(f"650x600+{x}+{y}")
    
    def create_widgets(self):
        # Основной фрейм с прокруткой
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text="🎛️ Настройка фильтров и сортировки",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        sort_frame = ctk.CTkFrame(main_frame)
        sort_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            sort_frame, 
            text="Сортировка:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Фрейм для выбора сортировки
        sort_settings_frame = ctk.CTkFrame(sort_frame)
        sort_settings_frame.pack(fill="x", pady=5)
        
        # Выбор столбца для сортировки
        ctk.CTkLabel(sort_settings_frame, text="Столбец:", font=("Arial", 12)).pack(side="left", padx=5)
        self.sort_column_combo = ctk.CTkComboBox(
            sort_settings_frame, 
            values=self.get_sortable_columns(),
            width=200,
            state="readonly"
        )
        self.sort_column_combo.pack(side="left", padx=5)
        if self.get_sortable_columns():
            self.sort_column_combo.set(self.get_sortable_columns()[0])
        
        # Выбор направления сортировки
        ctk.CTkLabel(sort_settings_frame, text="Направление:", font=("Arial", 12)).pack(side="left", padx=(20, 5))
        self.sort_direction_combo = ctk.CTkComboBox(
            sort_settings_frame, 
            values=["По возрастанию", "По убыванию"],
            width=150,
            state="readonly"
        )
        self.sort_direction_combo.pack(side="left", padx=5)
        self.sort_direction_combo.set("По возрастанию")
        
        # Кнопка применения сортировки
        sort_btn = ctk.CTkButton(
            sort_settings_frame,
            text="🔄 Применить сортировку",
            command=self.apply_sort_only,
            width=180,
            fg_color="#3498DB",
            hover_color="#2980B9"
        )
        sort_btn.pack(side="left", padx=10)
        
        # Разделитель
        separator1 = ctk.CTkFrame(main_frame, height=2)
        separator1.pack(fill="x", padx=10, pady=10)
        
        filter_frame = ctk.CTkFrame(main_frame)
        filter_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            filter_frame, 
            text="Фильтрация:",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Переключатель И/ИЛИ
        logic_frame = ctk.CTkFrame(filter_frame)
        logic_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            logic_frame, 
            text="Выполнение условий:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        self.logic_var = ctk.StringVar(value="AND")
        
        and_radio = ctk.CTkRadioButton(
            logic_frame, 
            text="выполняются все условия",
            variable=self.logic_var, 
            value="AND",
            font=("Arial", 11)
        )
        and_radio.pack(anchor="w", pady=2)
        
        or_radio = ctk.CTkRadioButton(
            logic_frame, 
            text="выполняется любое из условий", 
            variable=self.logic_var, 
            value="OR",
            font=("Arial", 11)
        )
        or_radio.pack(anchor="w", pady=2)
        
        # Разделитель
        separator2 = ctk.CTkFrame(filter_frame, height=2)
        separator2.pack(fill="x", padx=10, pady=10)
        
        # Заголовок условий
        conditions_label = ctk.CTkLabel(
            filter_frame,
            text="Условия фильтрации:",
            font=("Arial", 12, "bold")
        )
        conditions_label.pack(anchor="w", padx=10, pady=(0, 10))
        
        # Фрейм для условий с прокруткой
        self.conditions_frame = ctk.CTkFrame(filter_frame)
        self.conditions_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Кнопка добавления условия
        add_btn_frame = ctk.CTkFrame(filter_frame)
        add_btn_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(
            add_btn_frame,
            text="➕ Добавить условие",
            command=self.add_condition,
            fg_color="#27AE60",
            font=("Arial", 12)
        ).pack(side="left")
        
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", padx=10, pady=20)
        
        # Левая часть - сброс
        ctk.CTkButton(
            button_frame,
            text="🗑️ Сбросить все",
            command=self.reset_all,
            fg_color="#E74C3C",
            font=("Arial", 14),
            height=40
        ).pack(side="left", padx=(10, 5))
        
        # Правая часть - применение и закрытие
        ctk.CTkButton(
            button_frame,
            text="✅ Применить фильтры и сортировку",
            command=self.apply_filters_and_sort,
            fg_color="#27AE60",
            font=("Arial", 14, "bold"),
            height=40
        ).pack(side="right", padx=(10, 5))
        
        ctk.CTkButton(
            button_frame,
            text="❌ Закрыть",
            command=self.destroy,
            font=("Arial", 14),
            height=40
        ).pack(side="right", padx=(5, 10))
        
        # Добавляем первое условие
        self.add_condition()
    
    def get_sortable_columns(self):
        """Возвращает список колонок для сортировки"""
        excluded = ['created_date', 'total_amount', 'description', 'responsibilities', 'address']
        sortable = [col for col in self.columns if col not in excluded and not col.endswith('_blob')]
        
        # Конвертируем в русские названия
        return [translator.to_russian(col) for col in sortable]
    
    def apply_sort_only(self):
        """Применяет только сортировку без фильтров"""
        try:
            sort_clause = self.build_sort_clause()
            if sort_clause:
                self.master.current_sort = sort_clause
                self.master.current_filter = ""  # Сбрасываем фильтры
                self.master.apply_current_filter_and_sort()
                messagebox.showinfo("Успех", f"Сортировка применена: {sort_clause}")
            else:
                messagebox.showinfo("Информация", "Сортировка не выбрана")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось применить сортировку: {str(e)}")
    
    def build_sort_clause(self):
        """Строит SQL ORDER BY"""
        sort_column_russian = self.sort_column_combo.get()
        sort_direction = self.sort_direction_combo.get()
        
        if not sort_column_russian:
            return ""
        
        # Конвертируем русское название обратно в техническое
        sort_column = translator.to_tech(sort_column_russian)
        
        direction = "ASC" if sort_direction == "По возрастанию" else "DESC"
        return f"ORDER BY {sort_column} {direction}"
    
    def apply_filters_and_sort(self):
        """Применяет фильтры и сортировку"""
        try:
            where_clause = self.build_where_clause()
            sort_clause = self.build_sort_clause()
            
            print(f"SQL WHERE: {where_clause}")
            print(f"SQL ORDER: {sort_clause}")
            
            # Сохраняем в родительском окне
            self.master.current_filter = where_clause
            self.master.current_sort = sort_clause
            self.master.apply_current_filter_and_sort()
            
            if where_clause or sort_clause:
                message_text = ""
                if where_clause:
                    message_text += "Фильтры применены\n"
                if sort_clause:
                    message_text += f"Сортировка: {sort_clause}"
                
                messagebox.showinfo("Успех", message_text.strip())
            else:
                messagebox.showinfo("Информация", "Нет активных условий фильтрации и сортировки")
                self.master.current_filter = ""
                self.master.current_sort = ""
                self.master.apply_current_filter_and_sort()
            
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось применить настройки: {str(e)}")
    
    def reset_all(self):
        """Сбрасывает все фильтры и сортировку"""
        for condition in self.conditions[:]:
            self.remove_condition(condition['frame'])
        self.add_condition()  # Добавляем пустое условие
        
        # Сбрасываем сортировку
        if self.get_sortable_columns():
            self.sort_column_combo.set(self.get_sortable_columns()[0])
        self.sort_direction_combo.set("По возрастанию")
    
    def add_condition(self):
        """Добавляет новое условие фильтрации"""
        condition_frame = ctk.CTkFrame(self.conditions_frame)
        condition_frame.pack(fill="x", pady=5, padx=5)
        
        # Выбор столбца
        column_combo = ctk.CTkComboBox(
            condition_frame, 
            values=self.get_filterable_columns(),
            width=180,
            state="readonly"
        )
        column_combo.pack(side="left", padx=5)
        column_combo.set(self.get_filterable_columns()[0] if self.get_filterable_columns() else "")
        
        # Выбор оператора
        operator_combo = ctk.CTkComboBox(
            condition_frame, 
            values=["равно", "не равно", "содержит", "не содержит", 
                   "начинается с", "заканчивается на", "больше", "меньше", 
                   "больше или равно", "меньше или равно", "пусто", "не пусто"],
            width=140,
            state="readonly"
        )
        operator_combo.pack(side="left", padx=5)
        operator_combo.set("равно")
        
        # Поле значения
        value_entry = ctk.CTkEntry(
            condition_frame, 
            width=150, 
            placeholder_text="значение"
        )
        value_entry.pack(side="left", padx=5)
        
        # Обработчик изменения оператора
        operator_combo.configure(
            command=lambda op: self.on_operator_change(op, value_entry)
        )
        
        # Кнопка удаления
        delete_btn = ctk.CTkButton(
            condition_frame, 
            text="❌", 
            width=40,
            height=30,
            fg_color="#E74C3C",
            hover_color="#C0392B",
            command=lambda: self.remove_condition(condition_frame)
        )
        delete_btn.pack(side="left", padx=5)
        
        # Сохраняем условие
        condition_data = {
            'frame': condition_frame,
            'column': column_combo,
            'operator': operator_combo,
            'value': value_entry
        }
        self.conditions.append(condition_data)
    
    def on_operator_change(self, operator, value_entry):
        """Обрабатывает изменение оператора"""
        if operator in ["пусто", "не пусто"]:
            value_entry.configure(
                state="disabled", 
                placeholder_text="не требуется",
                fg_color="#5c5b5b"
            )
            value_entry.delete(0, "end")
        else:
            value_entry.configure(
                state="normal", 
                placeholder_text="значение",
                fg_color=["#f9f9fa", "#343638"]
            )
    
    def remove_condition(self, condition_frame):
        """Удаляет условие"""
        condition_frame.destroy()
        self.conditions = [cond for cond in self.conditions if cond['frame'] != condition_frame]
    
    def get_filterable_columns(self):
        """Возвращает список колонок для фильтрации"""
        excluded = ['created_date', 'total_amount']
        filterable = [col for col in self.columns if col not in excluded and not col.endswith('_id')]
        
        # Конвертируем в русские названия
        return [translator.to_russian(col) for col in filterable]
    
    def build_where_clause(self):
        """Строит SQL WHERE clause из условий"""
        conditions = []
        
        for condition in self.conditions:
            column_russian = condition['column'].get()
            operator = condition['operator'].get()
            value = condition['value'].get().strip()
            
            if not column_russian or not operator:
                continue
                    
            if operator not in ["пусто", "не пусто"] and not value:
                continue
            
            # Конвертируем русское название в техническое
            column = translator.to_tech(column_russian)
            
            sql_condition = self.convert_to_sql(column, operator, value)
            if sql_condition:
                conditions.append(sql_condition)
        
        if not conditions:
            return ""
        
        logic_operator = self.logic_var.get()
        where_clause = f" {logic_operator} ".join(conditions)
        
        return f"WHERE {where_clause}" if where_clause else ""
    
    def convert_to_sql(self, column, operator, value):
        """Преобразует UI оператор в SQL условие"""
        operator_map = {
            'равно': '=',
            'не равно': '<>',
            'больше': '>',
            'меньше': '<',
            'больше или равно': '>=',
            'меньше или равно': '<='
        }
        
        if operator in operator_map:
            return f"{column} {operator_map[operator]} '{value}'"
        
        elif operator == 'содержит':
            return f"{column}::text ILIKE '%{value}%'"
        
        elif operator == 'не содержит':
            return f"{column}::text NOT ILIKE '%{value}%'"
        
        elif operator == 'начинается с':
            return f"{column}::text ILIKE '{value}%'"
        
        elif operator == 'заканчивается на':
            return f"{column}::text ILIKE '%{value}'"
        
        elif operator == 'пусто':
            return f"({column} IS NULL OR {column}::text = '')"
        
        elif operator == 'не пусто':
            return f"({column} IS NOT NULL AND {column}::text != '')"
        
        return None