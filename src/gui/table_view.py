import customtkinter as ctk
from tkinter import ttk, messagebox
import tkinter as tk
from .edit_form import EditForm
from .filter_dialog import FilterDialog
from .translations import translator
import logging

class TableView(ctk.CTkFrame):
    def __init__(self, parent, db, table_name, is_view=False):
        super().__init__(parent)
        self.db = db
        self.table_name = table_name
        self.is_view = is_view
        self.current_row = 0
        self.data = []
        self.columns = []
        self.current_filter = ""
        self.current_sort = ""
        
        self.pack(fill="both", expand=True)
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        # Верхняя панель управления
        self.create_control_panel()
        
        # Таблица для отображения данных
        self.create_table()
        
        # Нижняя панель для редактирования
        if not self.is_view:
            self.create_edit_panel()
    
    def create_control_panel(self):
        control_frame = ctk.CTkFrame(self)
        control_frame.pack(fill="x", padx=10, pady=5)
        search_frame = ctk.CTkFrame(control_frame)
        search_frame.pack(side="left", padx=5)
        
        # Выпадающий список для выбора столбца поиска
        search_columns = ["Все столбцы"] + [translator.to_russian(col) for col in self.columns]  # ← ЗДЕСЬ
        self.search_column = ctk.CTkComboBox(
            search_frame, 
            values=search_columns,
            width=140,
            state="readonly"
        )
        self.search_column.set("Все столбцы")
        self.search_column.pack(side="left", padx=2)
        
        # Поле ввода для поиска
        self.search_entry = ctk.CTkEntry(
            search_frame, 
            placeholder_text="Поиск...", 
            width=150
        )
        self.search_entry.pack(side="left", padx=2)
        self.search_entry.bind('<Return>', lambda e: self.search_data())
        
        # Кнопка поиска
        ctk.CTkButton(
            search_frame, 
            text="🔍 Найти", 
            command=self.search_data, 
            width=80
        ).pack(side="left", padx=2)
        
        # Кнопка сброса поиска
        ctk.CTkButton(
            search_frame, 
            text="🔄 Сброс", 
            command=self.load_data, 
            width=80
        ).pack(side="left", padx=2)
        
        center_frame = ctk.CTkFrame(control_frame)
        center_frame.pack(side="left", padx=20)
        
        # Кнопка фильтров
        ctk.CTkButton(
            center_frame,
            text="🔧 Фильтры и сортировка",
            command=self.show_filters_dialog,
            width=100,
            fg_color="#3498DB",
            hover_color="#2980B9"
        ).pack(side="left", padx=5)
    
    def create_table(self):
        # Фрейм для таблицы с прокруткой
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.tree = ttk.Treeview(table_frame, columns=[], show='headings', height=20)
        
        # Вертикальная прокрутка
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scroll.set)
        
        # Горизонтальная прокрутка
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=h_scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        if not self.is_view:
            self.tree.bind('<Double-1>', self.on_double_click)
    
    def create_edit_panel(self):
        edit_frame = ctk.CTkFrame(self)
        edit_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(edit_frame, text="➕ Добавить", command=self.add_record, 
                    fg_color="#33a4f5", hover_color="#287cb8").pack(side="left", padx=5)
        ctk.CTkButton(edit_frame, text="✏️ Редактировать", command=self.edit_record).pack(side="left", padx=5)
        ctk.CTkButton(edit_frame, text="🗑️ Удалить", command=self.delete_record,
                    fg_color="red", hover_color="dark red").pack(side="left", padx=5)

        nav_frame = ctk.CTkFrame(edit_frame)
        nav_frame.pack(side="right", padx=5)
        
        # Кнопки навигации
        self.first_btn = ctk.CTkButton(nav_frame, text="⏮️", command=self.first_row, width=40, height=28)
        self.first_btn.pack(side="left", padx=2)
        
        self.prev_btn = ctk.CTkButton(nav_frame, text="◀️", command=self.prev_row, width=40, height=28)
        self.prev_btn.pack(side="left", padx=2)
        
        self.position_label = ctk.CTkLabel(nav_frame, text="0 / 0", font=("Arial", 11), width=60)
        self.position_label.pack(side="left", padx=5)
        
        self.next_btn = ctk.CTkButton(nav_frame, text="▶️", command=self.next_row, width=40, height=28)
        self.next_btn.pack(side="left", padx=2)
        
        self.last_btn = ctk.CTkButton(nav_frame, text="⏭️", command=self.last_row, width=40, height=28)
        self.last_btn.pack(side="left", padx=2)

    def load_data(self):
        """Загружает данные"""
        self.data = self.db.get_table_data(self.table_name)
        self.columns = self.db.get_table_columns(self.table_name)
        self.update_display()
    
    def update_display(self):
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Очищаем все колонки
        for col in self.tree['columns']:
            self.tree.heading(col, text="")
        
        # Настраиваем колонки
        self.tree['columns'] = self.columns
        self.tree.configure(show='headings')
        
        # Устанавливаем названия для колонок
        for col in self.columns:
            russian_name = translator.to_russian(col)
            self.tree.heading(col, text=russian_name)
            self.tree.column(col, width=120, minwidth=80)
        
        # Обновляем выпадающие списки в панели управления
        self.update_control_panel()
        
        # Заполняем данными
        for row in self.data:
            # Преобразуем значения для отображения
            display_row = []
            for i, cell in enumerate(row):
                column_name = self.columns[i]
                
                if column_name == 'is_warehouse_manager':
                    if cell is True or str(cell).lower() in ['true', '1', 'yes', 'да']:
                        display_row.append("        ✓")
                    else:
                        display_row.append("")
                
                elif cell is None:
                    display_row.append("не указано")
                
                elif self.columns[i] == 'created_date':
                    # Форматирование даты-времени
                    if cell:
                        try:
                            if isinstance(cell, str):
                                if 'T' in cell:  # ISO format
                                    from datetime import datetime
                                    dt = datetime.fromisoformat(cell.replace('Z', '+00:00'))
                                    display_row.append(dt.strftime('%Y-%m-%d %H:%M'))
                                else:
                                    parts = cell.split(' ')
                                    if len(parts) == 2:
                                        date_part = parts[0]
                                        time_part = parts[1].split(':')[:2]
                                        display_row.append(f"{date_part} {':'.join(time_part)}")
                                    else:
                                        display_row.append(cell)
                            else:
                                display_row.append(cell.strftime('%Y-%m-%d %H:%M'))
                        except:
                            display_row.append(str(cell))
                    else:
                        display_row.append("")
                else:
                    display_row.append(str(cell))
            
            self.tree.insert("", "end", values=display_row)
        
        # Выделяем первую строку и обновляем навигацию
        if self.data:
            self.current_row = 0
            self.highlight_current_row()
            self.update_navigation_info()

    def update_control_panel(self):
        """Обновляет выпадающие списки в панели управления"""
        search_columns = ["Все столбцы"] + [translator.to_russian(col) for col in self.columns]  # ← ЗДЕСЬ
        self.search_column.configure(values=search_columns)

    # Методы навигации
    def first_row(self):
        self.current_row = 0
        self.highlight_current_row()
        self.update_navigation_info()
    
    def prev_row(self):
        if self.current_row > 0:
            self.current_row -= 1
            self.highlight_current_row()
            self.update_navigation_info()
    
    def next_row(self):
        if self.current_row < len(self.data) - 1:
            self.current_row += 1
            self.highlight_current_row()
            self.update_navigation_info()
    
    def last_row(self):
        if self.data:
            self.current_row = len(self.data) - 1
            self.highlight_current_row()
            self.update_navigation_info()
    
    def highlight_current_row(self):
        if self.data:
            items = self.tree.get_children()
            if items and self.current_row < len(items):
                self.tree.selection_set(items[self.current_row])
                self.tree.focus(items[self.current_row])
    
    def update_navigation_info(self):
        """Обновляет информацию о текущей позиции в навигации"""
        if self.data:
            total = len(self.data)
            current = self.current_row + 1
            self.position_label.configure(text=f"{current} / {total}")
        else:
            self.position_label.configure(text="0 / 0")

    def search_data(self):
        """Поиск данных по выбранному столбцу или по всем столбцам"""
        search_text = self.search_entry.get().strip()
        selected_column_display = self.search_column.get()
        
        if not search_text:
            messagebox.showinfo("Поиск", "Введите текст для поиска")
            return
        
        try:
            if selected_column_display == "Все столбцы":
                # Ищем по всем столбцам
                found = False
                for column in self.columns:
                    result = self.db.search_in_table(self.table_name, column, search_text)
                    if result:
                        self.data = result
                        self.update_display()
                        self.update_navigation_info()
                        messagebox.showinfo("Поиск", f"Найдено {len(result)} записей")
                        found = True
                        break
                
                if not found:
                    messagebox.showinfo("Поиск", "Записи не найдены")
            else:
                # Конвертируем русское название обратно в техническое
                column = translator.to_tech(selected_column_display)
                
                # Проверяем, что получили правильное техническое название
                if not column:
                    messagebox.showerror("Ошибка", f"Не удалось определить столбец: {selected_column_display}")
                    return
                
                # Логируем для отладки
                print(f"Поиск: таблица={self.table_name}, столбец='{column}' (из '{selected_column_display}'), текст='{search_text}'")
                
                result = self.db.search_in_table(self.table_name, column, search_text)
                if result:
                    self.data = result
                    self.update_display()
                    self.update_navigation_info()
                    messagebox.showinfo("Поиск", f"Найдено {len(result)} записей")
                else:
                    messagebox.showinfo("Поиск", "Записи не найдены")
                    
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при поиске: {str(e)}")

    def show_filters_dialog(self):
        """Показывает диалог фильтров"""
        try:
            FilterDialog(self, self.db, self.table_name, self.columns)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть фильтры: {str(e)}")

    def apply_current_filter(self):
        """Старый метод"""
        self.apply_current_filter_and_sort()

    def on_double_click(self, event):
        if not self.is_view:
            self.edit_record()
    
    def add_record(self):
        """Открывает форму для добавления новой записи"""
        if self.is_view:
            messagebox.showinfo("Информация", "Нельзя добавлять записи в представления (отчеты)")
            return
        
        try:
            form = EditForm(self, self.db, self.table_name)
            self.wait_window(form)
            self.load_data()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть форму добавления: {str(e)}")
    
    def edit_record(self):
        """Открывает форму для редактирования текущей записи"""
        if self.is_view:
            messagebox.showinfo("Информация", "Нельзя редактировать записи в представлениях (отчетах)")
            return
        
        if not self.data:
            messagebox.showinfo("Информация", "Нет данных для редактирования")
            return
        
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showinfo("Информация", "Выберите запись для редактирования")
            return
        
        try:
            item = selected_item[0]
            item_index = self.tree.index(item)
            
            if item_index >= len(self.data):
                messagebox.showerror("Ошибка", "Не удалось найти данные записи")
                return
            
            # Создаем словарь с данными записи
            record_data = {}
            for i, column in enumerate(self.columns):
                value = self.data[item_index][i]
                record_data[column] = value
            
            form = EditForm(self, self.db, self.table_name, record_data)
            self.wait_window(form)
            self.load_data()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть форму редактирования: {str(e)}")
    
    def delete_record(self):
        """Удаляет текущую запись"""
        if self.is_view:
            messagebox.showinfo("Информация", "Нельзя удалять записи из представлений (отчетов)")
            return
        
        if not self.data:
            messagebox.showinfo("Информация", "Нет данных для удаления")
            return
        
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showinfo("Информация", "Выберите запись для удаления")
            return
        
        try:
            item = selected_item[0]
            item_index = self.tree.index(item)
            
            if item_index >= len(self.data):
                messagebox.showerror("Ошибка", "Не удалось найти данные записи")
                return
            
            row_data = self.data[item_index]
            primary_key = self.db.get_primary_key(self.table_name)
            
            if not primary_key:
                messagebox.showerror("Ошибка", "Не удалось определить первичный ключ таблицы")
                return
            
            # Обработка составного ключа
            if isinstance(primary_key, list):
                # Для составного ключа получаем значения всех ключевых полей
                key_values = {}
                for pk_column in primary_key:
                    if pk_column in self.columns:
                        key_index = self.columns.index(pk_column)
                        key_values[pk_column] = row_data[key_index]
                    else:
                        messagebox.showerror("Ошибка", f"Не найдено ключевое поле: {pk_column}")
                        return
                
                # Формируем сообщение для подтверждения
                pk_display = ", ".join([f"{translator.to_russian(col)}={val}" for col, val in key_values.items()])
                
                table_russian_names = {
                    'employees': 'Сотрудники',
                    'warehouses': 'Склады', 
                    'positions': 'Должности',
                    'warehouse_staff': 'Персонал',
                    'products': 'Товары',
                    'income_invoices': 'Приходные накладные',
                    'income_invoice_items': 'Позиции прихода',
                    'outcome_invoices': 'Расходные накладные', 
                    'outcome_invoice_items': 'Позиции расхода'
                }
                
                table_name_ru = table_russian_names.get(self.table_name, self.table_name)
                
                confirm = messagebox.askyesno(
                    "Подтверждение удаления",
                    f"Вы уверены, что хотите удалить запись ({pk_display}) из таблицы '{table_name_ru}'?"
                )
                
                if confirm:
                    # Для составного ключа нужен специальный метод удаления
                    success = self.delete_composite_key_record(key_values)
                    if success:
                        messagebox.showinfo("Успех", "Запись успешно удалена")
                        self.load_data()
                    else:
                        messagebox.showerror("Ошибка", "Не удалось удалить запись")
            
            else:
                # Одиночный ключ
                key_index = self.columns.index(primary_key)
                key_value = row_data[key_index]
                
                table_russian_names = {
                    'employees': 'Сотрудники',
                    'warehouses': 'Склады', 
                    'positions': 'Должности',
                    'warehouse_staff': 'Персонал',
                    'products': 'Товары',
                    'income_invoices': 'Приходные накладные',
                    'income_invoice_items': 'Позиции прихода',
                    'outcome_invoices': 'Расходные накладные', 
                    'outcome_invoice_items': 'Позиции расхода'
                }
                
                table_name_ru = table_russian_names.get(self.table_name, self.table_name)
                column_name_ru = translator.to_russian(primary_key)
                
                confirm = messagebox.askyesno(
                    "Подтверждение удаления",
                    f"Вы уверены, что хотите удалить запись с {column_name_ru} = {key_value} из таблицы '{table_name_ru}'?"
                )
                
                if confirm:
                    success = self.db.delete_record(self.table_name, primary_key, key_value)
                    if success:
                        messagebox.showinfo("Успех", "Запись успешно удалена")
                        self.load_data()
                    else:
                        messagebox.showerror("Ошибка", "Нельзя удалить запись")
                        
        except ValueError as e:
            if "is not in list" in str(e):
                messagebox.showerror("Ошибка", "Ошибка определения первичного ключа. Возможно составной ключ.")
            else:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")

    def delete_composite_key_record(self, key_values):
        """Удаляет запись с составным первичным ключом"""
        try:
            # Формируем WHERE условие для всех ключевых полей
            conditions = []
            params = []
            
            for column, value in key_values.items():
                conditions.append(f"{column} = %s")
                params.append(value)
            
            where_clause = " AND ".join(conditions)
            query = f"DELETE FROM {self.table_name} WHERE {where_clause}"
            
            return self.db.execute_query(query, params)
            
        except Exception as e:
            messagebox.error(f"Ошибка удаления записи с составным ключом: {e}")
            return False
    
    def apply_current_filter_and_sort(self):
        """Применяет текущий фильтр и сортировку"""
        try:
            where_clause = self.current_filter if self.current_filter else ""
            sort_clause = self.current_sort if self.current_sort else ""
            
            query = f"SELECT * FROM {self.table_name} {where_clause} {sort_clause} LIMIT 100"
            
            print(f"FINAL QUERY: {query}")
            
            result = self.db.execute_query(query)
            
            if isinstance(result, list):
                self.data = result
                self.update_display()
                self.update_navigation_info()
                
                if result:
                    filter_info = "с фильтрами" if where_clause else ""
                    sort_info = "с сортировкой" if sort_clause else ""
                    info_parts = [part for part in [filter_info, sort_info] if part]
                    info_text = f"Найдено {len(result)} записей {' и '.join(info_parts)}" if info_parts else f"Найдено {len(result)} записей"
                else:
                    messagebox.showinfo("Фильтры", "Записи не найдены")
            else:
                messagebox.showerror("Ошибка", "Не удалось применить фильтры и сортировку")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при применении настроек: {str(e)}")