import customtkinter as ctk
from tkinter import messagebox
from database.db_handler import Database
from .translations import translator

class EditForm(ctk.CTkToplevel):
    def __init__(self, parent, db, table_name, record_data=None):
        super().__init__(parent)
        self.db = db
        self.table_name = table_name
        self.record_data = record_data or {}
        self.is_edit = record_data is not None
        
        self.title("Добавить запись" if not self.is_edit else "Редактировать запись")
        self.geometry("600x700")
        self.resizable(True, True)
        
        self.center_window()
        self.grab_set()
        self.transient(parent)
        
        self.create_widgets()
        self.load_table_structure()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"600x700+{x}+{y}")
    
    def create_widgets(self):
        """Создает элементы формы"""
        # Основной фрейм с прокруткой
        self.main_frame = ctk.CTkScrollableFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        title_text = "➕ Добавить запись" if not self.is_edit else "✏️ Редактировать запись"
        title_label = ctk.CTkLabel(
            self.main_frame,
            text=title_text,
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Фрейм для полей ввода
        self.form_frame = ctk.CTkFrame(self.main_frame)
        self.form_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Словарь для хранения виджетов полей ввода
        self.entry_widgets = {}
        
        # Фрейм для кнопок
        self.button_frame = ctk.CTkFrame(self.main_frame)
        self.button_frame.pack(fill="x", padx=10, pady=10)
        
        # Кнопки
        self.ok_button = ctk.CTkButton(
            self.button_frame,
            text="✅ ОК",
            command=self.on_ok,
            fg_color="#27AE60",
            hover_color="#219955",
            font=("Arial", 14, "bold"),
            height=40
        )
        self.ok_button.pack(side="right", padx=(10, 5), pady=5)
        
        self.cancel_button = ctk.CTkButton(
            self.button_frame,
            text="❌ Отмена",
            command=self.on_cancel,
            fg_color="#E74C3C",
            hover_color="#C0392B",
            font=("Arial", 14, "bold"),
            height=40
        )
        self.cancel_button.pack(side="right", padx=(5, 10), pady=5)
    
    def load_table_structure(self):
        """Загружает структуру таблицы и создает поля ввода"""
        columns = self.db.get_table_columns(self.table_name)
        
        if not columns:
            messagebox.showerror("Ошибка", "Не удалось загрузить структуру таблица")
            self.destroy()
            return
        
        # Получаем первичный ключ
        self.primary_key = self.db.get_primary_key(self.table_name)
        
        for i, column in enumerate(columns):
            # Обрабатываем таблицы позиций накладных
            if self.table_name in ['income_invoice_items', 'outcome_invoice_items']:
                if self.handle_invoice_items_fields(column):
                    continue
            
            # Обрабатываем таблицы накладных
            elif self.table_name in ['income_invoices', 'outcome_invoices']:
                if self.handle_invoice_fields(column):
                    continue
            
            # Правила для таблицы warehouse_staff
            elif self.table_name == 'warehouse_staff':
                if self.handle_warehouse_staff_fields(column):
                    continue
            else:
                # Общие правила
                if self.is_auto_increment(column):
                    continue
                
                if self.is_edit and column == 'is_warehouse_manager':
                    continue
                
                if self.is_edit and self.table_name == 'employees' and column == 'inn':
                    continue
                
                if column in ['created_date', 'total_amount', 'hire_date']:
                    continue
            
            # Пропускаем технические поля
            if column in ['created_date', 'total_amount']:
                continue

            # Создаем фрейм для строки
            row_frame = ctk.CTkFrame(self.form_frame)
            row_frame.pack(fill="x", padx=5, pady=8)
            
            # Метка поля
            label = ctk.CTkLabel(
                row_frame,
                text=translator.to_russian(column),
                font=("Arial", 12),
                width=180,
                anchor="w"
            )
            label.pack(side="left", padx=(10, 5), pady=5)
            
            # Создаем соответствующий виджет
            widget = self.create_field_widget(row_frame, column)
            self.entry_widgets[column] = widget
            
            # Делаем первичный ключ read-only при редактировании
            if self.is_edit and column == self.primary_key:
                if hasattr(widget, 'configure'):
                    widget.configure(state="readonly")
                elif isinstance(widget, dict) and widget.get('type') == 'date':
                    for field in ['day', 'month', 'year']:
                        if field in widget:
                            widget[field].configure(state="readonly")
    
    def create_field_widget(self, parent, column):
        """Создает виджет для поля в зависимости от его типа"""
        # Получаем текущее значение
        current_value = self.record_data.get(column, '')
        
        # Обрабатываем None значения
        if current_value is None:
            current_value = ''
        else:
            current_value = str(current_value)

        # Специальная обработка для checkbox
        if column == 'is_warehouse_manager':
            return self.create_checkbox_widget(parent, current_value)
        
        # Проверяем является ли поле внешним ключом
        foreign_key_info = self.get_foreign_key_info(column)
        if foreign_key_info:
            return self.create_foreign_key_widget(parent, column, foreign_key_info, current_value)
        
        # Проверяем является ли поле датой
        elif self.is_date_field(column):
            return self.create_date_widget(parent, current_value)
        
        # Проверяем является ли поле текстовым
        elif self.is_text_field(column):
            return self.create_text_widget(parent, current_value)
        
        # Обычное текстовое поле
        else:
            return self.create_entry_widget(parent, current_value)

    def get_foreign_key_info(self, column):
        """Определяет информацию о внешнем ключе"""
        if self.table_name == 'income_invoice_items' and column == 'invoice_id':
            return ('income_invoices', 'invoice_id', 'invoice_id')
        
        elif self.table_name == 'outcome_invoice_items' and column == 'invoice_id':
            return ('outcome_invoices', 'invoice_id', 'invoice_id')
        
        foreign_keys = {
            'manager_inn': ('employees', 'inn', 'inn'),
            'received_by_inn': ('employees', 'inn', 'inn'),
            'issued_by_inn': ('employees', 'inn', 'inn'),
            'employee_inn': ('employees', 'inn', 'inn'),
            
            'warehouse_id': ('warehouses', 'warehouse_id', 'warehouse_id'),
            'position_id': ('positions', 'position_id', 'position_id'),
            'product_id': ('products', 'product_id', 'product_id')
        }
        
        return foreign_keys.get(column)

    def create_foreign_key_widget(self, parent, column, fk_info, current_value):
        """Создает виджет для внешнего ключа"""
        table_name, id_column, display_column = fk_info
        
        try:
            query = f"SELECT {id_column} FROM {table_name} ORDER BY {id_column}"
            result = self.db.execute_query(query)
            
            if result:
                values = [str(row[0]) for row in result if row[0] is not None]
                
                combo = ctk.CTkComboBox(
                    parent,
                    values=values,
                    width=300,
                    state="readonly"
                )
                combo.pack(side="left", fill="x", expand=True, padx=5, pady=5)
                
                if current_value and current_value in values:
                    combo.set(current_value)
                elif values:
                    combo.set(values[0])
                
                return combo
        except Exception as e:
            print(f"Ошибка загрузки внешнего ключа: {e}")
        return self.create_entry_widget(parent, current_value)

    def create_date_widget(self, parent, current_value):
        """Создает виджет для ввода даты"""
        date_frame = ctk.CTkFrame(parent)
        date_frame.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        
        # Разбиваем текущую дату на компоненты
        day, month, year = "", "", ""
        if current_value:
            try:
                parts = current_value.split('-')
                if len(parts) == 3:
                    year, month, day = parts
                    day = day.lstrip('0')
                    month = month.lstrip('0')
            except:
                pass
        
        # Поле для дня
        day_entry = ctk.CTkEntry(date_frame, width=40, placeholder_text="ДД")
        day_entry.pack(side="left", padx=2)
        if day:
            day_entry.insert(0, day)
        
        ctk.CTkLabel(date_frame, text="/", width=10).pack(side="left")
        
        # Поле для месяца
        month_entry = ctk.CTkEntry(date_frame, width=40, placeholder_text="ММ")
        month_entry.pack(side="left", padx=2)
        if month:
            month_entry.insert(0, month)
        
        ctk.CTkLabel(date_frame, text="/", width=10).pack(side="left")
        
        # Поле для года
        year_entry = ctk.CTkEntry(date_frame, width=60, placeholder_text="ГГГГ")
        year_entry.pack(side="left", padx=2)
        if year:
            year_entry.insert(0, year)
        
        # Сохраняем все три поля как один виджет
        date_widget = {
            'type': 'date',
            'day': day_entry,
            'month': month_entry,
            'year': year_entry
        }
        
        return date_widget

    def create_text_widget(self, parent, current_value):
        """Создает многострочное текстовое поле"""
        text_widget = ctk.CTkTextbox(parent, height=80)
        text_widget.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        
        if current_value:
            text_widget.insert("1.0", current_value)
        
        return text_widget

    def create_entry_widget(self, parent, current_value):
        """Создает обычное поле ввода"""
        entry = ctk.CTkEntry(parent, height=35)
        entry.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        
        if current_value:
            entry.insert(0, current_value)
        
        return entry

    def create_checkbox_widget(self, parent, current_value):
        """Создает чекбокс для булевых полей"""
        checkbox_var = ctk.BooleanVar()
        
        # Устанавливаем значение из текущих данных
        if current_value.lower() in ['true', '1', 'yes', 'да']:
            checkbox_var.set(True)
        else:
            checkbox_var.set(False)
        
        checkbox = ctk.CTkCheckBox(
            parent,
            text="Главный",
            variable=checkbox_var,
            font=("Arial", 12)
        )
        checkbox.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        
        return {
            'type': 'checkbox',
            'widget': checkbox,
            'var': checkbox_var
        }

    def is_date_field(self, column):
        """Проверяет является ли поле датой"""
        date_fields = ['birth_date', 'hire_date', 'invoice_date']
        return column in date_fields or column.endswith('_date')
    
    def is_text_field(self, column):
        """Проверяет является ли поле текстовым"""
        text_fields = ['description', 'responsibilities', 'address']
        return column in text_fields
    
    def is_auto_increment(self, column):
        """Проверяет является ли поле auto-increment"""
        auto_increment_fields = ['warehouse_id', 'position_id', 'product_id', 'invoice_id', 'item_id']
        return column in auto_increment_fields or column.endswith('_id')

    def handle_invoice_items_fields(self, column):
        """Обрабатывает поля таблиц позиций накладных"""
        if self.table_name not in ['income_invoice_items', 'outcome_invoice_items']:
            return False
        
        # Поля которые всегда показываем
        if column in ['invoice_id', 'product_id', 'nomenclature_number', 'quantity', 'unit_price']:
            return False
        
        # Поля которые всегда скрываем
        if column in ['item_id']:
            return True
        
        return False

    def handle_invoice_fields(self, column):
        """Обрабатывает поля таблиц накладных"""
        if self.table_name not in ['income_invoices', 'outcome_invoices']:
            return False
        
        # Поля которые всегда показываем
        if column in ['warehouse_id', 'invoice_number', 'supplier_name', 'customer_name', 
                    'received_by_inn', 'issued_by_inn']:
            return False
        
        # Поля которые всегда скрываем
        if column in ['invoice_date', 'total_amount', 'created_date']:
            return True
        
        # Для остальных полей применяем общие правила
        if self.is_auto_increment(column):
            return True
        
        return False

    def handle_warehouse_staff_fields(self, column):
        """Обрабатывает поля таблицы warehouse_staff"""
        if self.table_name != 'warehouse_staff':
            return False
    
        if not self.is_edit:
            if column in ['hire_date']:
                return True
            return False
        
        if column in ['position_id', 'salary']:
            return False
        else:
            return True

    def get_form_data(self):
        """Получает данные из формы"""
        data = {}
        
        for column, widget in self.entry_widgets.items():
            value = None

            if isinstance(widget, dict) and widget.get('type') == 'checkbox':
                value = widget['var'].get()
            
            elif isinstance(widget, dict) and widget.get('type') == 'date':
                # Обработка даты
                day = widget['day'].get().strip()
                month = widget['month'].get().strip()
                year = widget['year'].get().strip()
                
                if all([day, month, year]):
                    # Форматируем дату в YYYY-MM-DD
                    value = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            
            elif isinstance(widget, ctk.CTkComboBox):
                value = widget.get().strip()
                if not value:
                    value = None
            
            elif isinstance(widget, ctk.CTkTextbox):
                value = widget.get("1.0", "end-1c").strip()
                if not value:
                    value = None
            
            elif isinstance(widget, ctk.CTkEntry):
                value = widget.get().strip()
                if not value:
                    value = None
            
            else:
                value = None
            
            # Добавляем значение только если оно не пустое или поле обязательное
            if value is not None or self.is_required_field(column):
                data[column] = value
        
        return data
    
    def is_required_field(self, column):
        """Проверяет является ли поле обязательным"""
        required_fields = ['inn', 'full_name', 'name', 'position_name', 
                          'product_name', 'invoice_number', 'supplier_name', 
                          'customer_name', 'nomenclature_number', 'warehouse_id']
        return column in required_fields
    
    def validate_form(self, data):
        """Валидирует данные формы"""
        # Проверка обязательных полей
        for column in self.entry_widgets.keys():
            if self.is_required_field(column) and not data.get(column):
                messagebox.showerror("Ошибка", f"Поле '{translator.to_russian(column)}' обязательно для заполнения")
                return False
        
        # Валидация конкретных полей
        if 'inn' in data and data['inn']:
            if not data['inn'].isdigit() or len(data['inn']) != 12:
                messagebox.showerror("Ошибка", "ИНН должен содержать 12 цифр")
                return False
        
        if 'email' in data and data['email']:
            if '@' not in data['email']:
                messagebox.showerror("Ошибка", "Некорректный email адрес")
                return False
        
        if 'quantity' in data and data['quantity']:
            try:
                quantity = int(data['quantity'])
                if quantity <= 0:
                    messagebox.showerror("Ошибка", "Количество должно быть положительным числом")
                    return False
            except ValueError:
                messagebox.showerror("Ошибка", "Количество должно быть числом")
                return False
        
        if 'unit_price' in data and data['unit_price']:
            try:
                price = float(data['unit_price'])
                if price < 0:
                    messagebox.showerror("Ошибка", "Цена не может быть отрицательной")
                    return False
            except ValueError:
                messagebox.showerror("Ошибка", "Цена должна быть числом")
                return False
        
        return True
    
    def on_ok(self):
        """Обработчик кнопки ОК"""
        data = self.get_form_data()
        
        if not self.validate_form(data):
            return
        
        try:
            if self.is_edit:
                # Редактирование существующей записи
                if isinstance(self.primary_key, list):
                    # Составной первичный ключ
                    where_parts = []
                    where_values = []
                    
                    for pk in self.primary_key:
                        where_parts.append(f"{pk} = %s")
                        where_values.append(self.record_data[pk])
                    
                    # Удаляем ключи из данных для обновления
                    for pk in self.primary_key:
                        if pk in data:
                            del data[pk]
                    
                    # Строим WHERE условие
                    where_clause = " AND ".join(where_parts)
                    
                    # Выполняем UPDATE с составным WHERE
                    success = self.update_record_with_where(
                        self.table_name, 
                        where_clause, 
                        where_values, 
                        data
                    )
                else:
                    # Одиночный первичный ключ
                    success = self.db.update_record(
                        self.table_name,
                        self.primary_key,
                        self.record_data[self.primary_key],
                        data
                    )
                
                if success:
                    messagebox.showinfo("Успех", "Запись успешно обновлена")
                else:
                    messagebox.showerror("Ошибка", "Не удалось обновить запись")
            else:
                # Добавление новой записи
                success = self.db.insert_record(self.table_name, data)
                if success:
                    messagebox.showinfo("Успех", "Запись успешно добавлена")
                else:
                    messagebox.showerror("Ошибка", "Не удалось добавить запись")
            
            # Закрываем форму
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")

    def update_record_with_where(self, table_name, where_clause, where_values, data):
        """Обновляет запись с произвольным WHERE условием"""
        if not data:
            return False
        
        set_parts = []
        values = []
        
        for col, val in data.items():
            set_parts.append(f"{col} = %s")
            values.append(val)
        
        # Добавляем значения для WHERE
        values.extend(where_values)
        
        query = f"UPDATE {table_name} SET {', '.join(set_parts)} WHERE {where_clause}"
        return self.db.execute_query(query, values)
    
    def on_cancel(self):
        """Обработчик кнопки Отмена"""
        self.destroy()