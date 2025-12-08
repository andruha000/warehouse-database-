import customtkinter as ctk
from tkinter import ttk, messagebox
from database.db_handler import Database

class InvoiceForm(ctk.CTkToplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.invoice_items = [] 
        self.warehouse_map = {}
        self.title("➕ Новая приходная накладная")
        self.geometry("900x700")
        self.center_window()
        
        self.grab_set()
        self.transient(parent)
        
        self.create_widgets()
        self.load_warehouses()
        self.load_products()
        self.load_employees()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"900x700+{x}+{y}")
    
    def create_widgets(self):
        # Основной фрейм
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text="📥 Новая приходная накладная",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Фрейм для данных накладной
        invoice_frame = ctk.CTkFrame(main_frame)
        invoice_frame.pack(fill="x", padx=10, pady=10)
        
        # Поля накладной
        ctk.CTkLabel(invoice_frame, text="Склад:", font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.warehouse_combo = ctk.CTkComboBox(invoice_frame, values=[], width=200)
        self.warehouse_combo.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ctk.CTkLabel(invoice_frame, text="Номер накладной:", font=("Arial", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.invoice_number_entry = ctk.CTkEntry(invoice_frame, width=200)
        self.invoice_number_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ctk.CTkLabel(invoice_frame, text="Поставщик:", font=("Arial", 12)).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.supplier_entry = ctk.CTkEntry(invoice_frame, width=200)
        self.supplier_entry.grid(row=2, column=1, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(invoice_frame, text="Кто принял (ИНН):", font=("Arial", 12)).grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.received_by_combo = ctk.CTkComboBox(invoice_frame, values=[], width=200)
        self.received_by_combo.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        # Разделитель
        separator = ctk.CTkFrame(main_frame, height=2)
        separator.pack(fill="x", padx=10, pady=10)
        
        # Фрейм для добавления позиций
        items_frame = ctk.CTkFrame(main_frame)
        items_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(items_frame, text="Добавить позицию:", font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))
        
        # Поля для новой позиции
        item_form_frame = ctk.CTkFrame(items_frame)
        item_form_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(item_form_frame, text="Товар:", font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5)
        self.product_combo = ctk.CTkComboBox(item_form_frame, values=[], width=150)
        self.product_combo.grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(item_form_frame, text="Номенк. номер:", font=("Arial", 12)).grid(row=0, column=2, padx=5, pady=5)
        self.nomenclature_entry = ctk.CTkEntry(item_form_frame, width=120)
        self.nomenclature_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ctk.CTkLabel(item_form_frame, text="Количество:", font=("Arial", 12)).grid(row=0, column=4, padx=5, pady=5)
        self.quantity_entry = ctk.CTkEntry(item_form_frame, width=80)
        self.quantity_entry.grid(row=0, column=5, padx=5, pady=5)
        
        ctk.CTkLabel(item_form_frame, text="Цена:", font=("Arial", 12)).grid(row=0, column=6, padx=5, pady=5)
        self.price_entry = ctk.CTkEntry(item_form_frame, width=80)
        self.price_entry.grid(row=0, column=7, padx=5, pady=5)
        
        add_item_btn = ctk.CTkButton(
            item_form_frame,
            text="➕ Добавить позицию",
            command=self.add_item,
            fg_color="#27AE60"
        )
        add_item_btn.grid(row=0, column=8, padx=10, pady=5)
        
        # Таблица добавленных позиций
        self.items_tree = ttk.Treeview(
            items_frame,
            columns=("product", "nomenclature", "quantity", "price", "total"),
            show="headings",
            height=8
        )
        self.items_tree.heading("product", text="Товар")
        self.items_tree.heading("nomenclature", text="Номенк. номер")
        self.items_tree.heading("quantity", text="Количество")
        self.items_tree.heading("price", text="Цена")
        self.items_tree.heading("total", text="Сумма")
        
        self.items_tree.column("product", width=150)
        self.items_tree.column("nomenclature", width=120)
        self.items_tree.column("quantity", width=80)
        self.items_tree.column("price", width=80)
        self.items_tree.column("total", width=100)
        
        self.items_tree.pack(fill="x", pady=10)
        
        # Кнопка удаления позиции
        remove_item_btn = ctk.CTkButton(
            items_frame,
            text="🗑️ Удалить выбранную позицию",
            command=self.remove_item,
            fg_color="#E74C3C"
        )
        remove_item_btn.pack(anchor="e", pady=5)
        
        # Итоговая сумма
        self.total_label = ctk.CTkLabel(
            items_frame,
            text="Общая сумма: 0.00 ₽",
            font=("Arial", 16, "bold")
        )
        self.total_label.pack(anchor="e", pady=10)
        
        # Кнопки сохранения/отмены
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", padx=10, pady=10)
        
        self.save_btn = ctk.CTkButton(
            button_frame,
            text="💾 Сохранить накладную",
            command=self.save_invoice,
            fg_color="#27AE60",
            font=("Arial", 14, "bold"),
            height=40
        )
        self.save_btn.pack(side="right", padx=(10, 5))
        
        self.cancel_btn = ctk.CTkButton(
            button_frame,
            text="❌ Отмена",
            command=self.destroy,
            fg_color="#E74C3C",
            font=("Arial", 14, "bold"),
            height=40
        )
        self.cancel_btn.pack(side="right", padx=(5, 10))
    
    
    def load_products(self):
        """Загружает список товаров"""
        try:
            products = self.db.execute_query("SELECT product_id, product_name FROM products")
            if products:
                product_list = [f"{p[1]}" for p in products]  # Только названия
                self.product_combo.configure(values=product_list)
                if product_list:
                    self.product_combo.set(product_list[0])
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить товары: {e}")
    
    def add_item(self):
        """Добавляет позицию в таблицу"""
        try:
            product_display = self.product_combo.get()
            nomenclature = self.nomenclature_entry.get()
            quantity = self.quantity_entry.get()
            price = self.price_entry.get()
            
            # Валидация
            if not all([product_display, nomenclature, quantity, price]):
                messagebox.showerror("Ошибка", "Все поля позиции должны быть заполнены")
                return
            
            quantity = int(quantity)
            price = float(price)
            
            if quantity <= 0:
                messagebox.showerror("Ошибка", "Количество должно быть положительным")
                return
            
            if price < 0:
                messagebox.showerror("Ошибка", "Цена не может быть отрицательной")
                return
            
            total = quantity * price
            
            # Добавляем в таблицу
            self.items_tree.insert("", "end", values=(
                product_display, nomenclature, quantity, f"{price:.2f}", f"{total:.2f}"
            ))
            
            # Находим ID товара по названию
            product_id = None
            products = self.db.execute_query("SELECT product_id, product_name FROM products")
            for p_id, p_name in products:
                if p_name == product_display:
                    product_id = p_id
                    break
            
            if not product_id:
                messagebox.showerror("Ошибка", "Не удалось найти ID товара")
                return
            
            # Сохраняем данные для БД
            self.invoice_items.append({
                'product_id': product_id,
                'nomenclature_number': nomenclature,
                'quantity': quantity,
                'unit_price': price
            })
            
            # Обновляем общую сумму
            self.update_total()
            
            # Очищаем поля
            self.nomenclature_entry.delete(0, "end")
            self.quantity_entry.delete(0, "end")
            self.price_entry.delete(0, "end")
            
        except ValueError:
            messagebox.showerror("Ошибка", "Количество и цена должны быть числами")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить позицию: {e}")
    
    def remove_item(self):
        """Удаляет выбранную позицию"""
        selected = self.items_tree.selection()
        if selected:
            index = self.items_tree.index(selected[0])
            self.items_tree.delete(selected[0])
            self.invoice_items.pop(index)
            self.update_total()
    
    def update_total(self):
        """Обновляет общую сумму"""
        total = sum(item['quantity'] * item['unit_price'] for item in self.invoice_items)
        self.total_label.configure(text=f"Общая сумма: {total:.2f} ₽")
    
    def save_invoice(self):
        """Сохраняет накладную и все позиции в БД"""
        try:
            # Валидация основной формы
            if not all([
                self.warehouse_combo.get(),
                self.invoice_number_entry.get(),
                self.supplier_entry.get()
            ]):
                messagebox.showerror("Ошибка", "Заполните все поля накладной")
                return
            
            if not self.invoice_items:
                messagebox.showerror("Ошибка", "Добавьте хотя бы одну позицию")
                return
            
            # Находим ID склада по названию
            warehouse_id = None
            warehouses = self.db.execute_query("SELECT warehouse_id, name FROM warehouses")
            for w_id, w_name in warehouses:
                if w_name == self.warehouse_combo.get():
                    warehouse_id = w_id
                    break
            
            if not warehouse_id:
                messagebox.showerror("Ошибка", "Не удалось найти ID склада")
                return
            
            # 1. Сохраняем основную накладную
            invoice_data = {
                'warehouse_id': warehouse_id,
                'invoice_number': self.invoice_number_entry.get(),
                'supplier_name': self.supplier_entry.get(),
                'total_amount': sum(item['quantity'] * item['unit_price'] for item in self.invoice_items)
            }
            
            invoice_success = self.db.insert_record('income_invoices', invoice_data)
            
            if not invoice_success:
                messagebox.showerror("Ошибка", "Не удалось сохранить накладную")
                return
            
            # 2. Получаем ID созданной накладной
            result = self.db.execute_query(
                "SELECT invoice_id FROM income_invoices WHERE invoice_number = %s",
                (invoice_data['invoice_number'],)
            )
            
            if not result:
                messagebox.showerror("Ошибка", "Не удалось получить ID накладной")
                return
            
            invoice_id = result[0][0]
            
            # 3. Сохраняем все позиции
            for item in self.invoice_items:
                item_data = item.copy()
                item_data['invoice_id'] = invoice_id
                
                item_success = self.db.insert_record('income_invoice_items', item_data)
                if not item_success:
                    messagebox.showerror("Ошибка", "Не удалось сохранить некоторые позиции")
                    return
            
            messagebox.showinfo("Успех", "Накладная и все позиции успешно сохранены!")
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить накладную: {e}")
    
    def load_warehouses(self):
        """Загружает список складов (ID + название)"""
        try:
            warehouses = self.db.execute_query("SELECT warehouse_id, name FROM warehouses ORDER BY warehouse_id")
            if warehouses:
                self.warehouse_map = {}
                warehouse_list = []
                
                for w_id, w_name in warehouses:
                    display_text = f"{w_id} - {w_name}"
                    self.warehouse_map[display_text] = w_id
                    warehouse_list.append(display_text)
                
                self.warehouse_combo.configure(values=warehouse_list)
                if warehouse_list:
                    self.warehouse_combo.set(warehouse_list[0])
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить склады: {e}")

    def load_employees(self):
        """Загружает список сотрудников"""
        try:
            employees = self.db.execute_query("SELECT inn FROM employees ORDER BY inn")
            if employees:
                employee_list = [str(e[0]) for e in employees]
                self.received_by_combo.configure(values=employee_list)
                if employee_list:
                    self.received_by_combo.set(employee_list[0])
        except Exception as e:
            print(f"Не удалось загрузить сотрудников: {e}")

    def save_invoice(self):
        """Сохраняет накладную и все позиции в БД"""
        try:
            # Валидация основной формы
            if not all([
                self.warehouse_combo.get(),
                self.invoice_number_entry.get(),
                self.supplier_entry.get()
            ]):
                messagebox.showerror("Ошибка", "Заполните все поля накладной")
                return
            
            if not self.invoice_items:
                messagebox.showerror("Ошибка", "Добавьте хотя бы одну позицию")
                return
            
            # Получаем ID склада из комбобокса
            warehouse_display = self.warehouse_combo.get()
            warehouse_id = self.warehouse_map.get(warehouse_display)
            
            print(f"DEBUG: warehouse_display = '{warehouse_display}'")  # Для отладки
            print(f"DEBUG: warehouse_map = {self.warehouse_map}")  # Для отладки
            print(f"DEBUG: warehouse_id = {warehouse_id}")  # Для отладки
            
            if not warehouse_id:
                messagebox.showerror("Ошибка", f"Не удалось определить ID склада для '{warehouse_display}'")
                return
            
            # Получаем ИНН сотрудника
            received_by_inn = self.received_by_combo.get().strip()
            if not received_by_inn:
                received_by_inn = None
            
            # Сохраняем основную накладную
            invoice_data = {
                'warehouse_id': warehouse_id,
                'invoice_number': self.invoice_number_entry.get(),
                'supplier_name': self.supplier_entry.get(),
                'received_by_inn': received_by_inn,
                'total_amount': sum(item['quantity'] * item['unit_price'] for item in self.invoice_items)
            }
            
            invoice_success = self.db.insert_record('income_invoices', invoice_data)
            
            if not invoice_success:
                messagebox.showerror("Ошибка", "Не удалось сохранить накладную")
                return
            
            # Получаем ID созданной накладной
            result = self.db.execute_query(
                "SELECT invoice_id FROM income_invoices WHERE invoice_number = %s",
                (invoice_data['invoice_number'],)
            )
            
            if not result:
                messagebox.showerror("Ошибка", "Не удалось получить ID накладной")
                return
            
            invoice_id = result[0][0]
            
            # Сохраняем все позиции
            for item in self.invoice_items:
                item_data = item.copy()
                item_data['invoice_id'] = invoice_id
                
                item_success = self.db.insert_record('income_invoice_items', item_data)
                if not item_success:
                    messagebox.showerror("Ошибка", "Не удалось сохранить некоторые позиции")
                    return
            
            messagebox.showinfo("Успех", "Накладная и все позиции успешно сохранены!")
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить накладную: {e}")