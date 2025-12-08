class ColumnTranslator:
    """Переводчик технических названий в русские и обратно"""
    
    TECH_TO_RUSSIAN = {
        # Общие поля
        'inn': 'ИНН',
        'full_name': 'ФИО',
        'birth_date': 'Дата рождения',
        'hire_date': 'Дата приема',
        'phone': 'Телефон',
        'email': 'Email',
        'name': 'Название склада',
        'manager_inn': 'Заведующий',
        'address': 'Адрес',
        'position_name': 'Должность',
        'salary_range_min': 'Мин. зарплата',
        'salary_range_max': 'Макс. зарплата',
        'responsibilities': 'Обязанности',
        'employee_inn': 'Сотрудник',
        'salary': 'Зарплата',
        'product_name': 'Название товара',
        'description': 'Описание',
        'unit': 'Единица измерения',
        'invoice_number': 'Номер накладной',
        'invoice_date': 'Дата накладной',
        'supplier_name': 'Поставщик',
        'received_by_inn': 'Принял',
        'nomenclature_number': 'Номенк. номер',
        'quantity': 'Количество',
        'unit_price': 'Цена за единицу',
        'customer_name': 'Покупатель',
        'issued_by_inn': 'Выдал',
        'is_warehouse_manager': 'Главный',
        'created_date': 'Дата создания',
        'total_amount': 'Общая сумма',
        
        # ID поля
        'warehouse_id': 'ID склада',
        'position_id': 'ID должности',
        'product_id': 'ID товара',
        'invoice_id': 'ID накладной',
        'item_id': 'ID позиции',
        
        # Отчеты
        'склад': 'Склад',
        'товар': 'Товар',
        'единица_измерения': 'Единица измерения',
        'проданное_количество': 'Проданное кол-во',
        'общая_выручка': 'Общая выручка',
        'выручка': 'Выручка',
        'себестоимость': 'Себестоимость',
        'прибыль': 'Прибыль',
        'фио': 'ФИО',
        'возраст': 'Возраст',
        'телефон': 'Телефон',
        'почта': 'Почта',
        'количество_сотрудников': 'Кол-во сотрудников',
        'средняя_зарплата': 'Средняя зарплата',
        'мин_зарплата': 'Мин. зарплата',
        'макс_зарплата': 'Макс. зарплата',
        'сотрудник': 'Сотрудник',
        'должность': 'Должность',
        'зарплата': 'Зарплата',
        'колво_оформленных_продаж': 'Продажи',
        'эффективность': 'Эффективность',
        'остаток': 'Остаток',
    }
    
    RUSSIAN_TO_TECH = {

    }
    
    # Инициализация обратного словаря
    @classmethod
    def _init_reverse_dict(cls):
        if not cls.RUSSIAN_TO_TECH:
            cls.RUSSIAN_TO_TECH = {v: k for k, v in cls.TECH_TO_RUSSIAN.items()}
    
    @classmethod
    def to_russian(cls, tech_name):
        """Конвертирует техническое название в русское"""
        if tech_name.endswith('_id') and tech_name != 'manager_inn':
            if tech_name in cls.TECH_TO_RUSSIAN:
                return cls.TECH_TO_RUSSIAN[tech_name]
            base_name = tech_name.replace('_id', '')
            if base_name in cls.TECH_TO_RUSSIAN:
                return f"ID {cls.TECH_TO_RUSSIAN[base_name].lower()}"
            return 'ID'
        
        # Проверяем в словаре
        if tech_name in cls.TECH_TO_RUSSIAN:
            return cls.TECH_TO_RUSSIAN[tech_name]
        
        return tech_name.replace('_', ' ').title()
    
    @classmethod
    def to_tech(cls, russian_name):
        """Конвертирует русское название в техническое"""
        cls._init_reverse_dict()  # Инициализируем при первом вызове
        
        # Проверяем в словаре
        if russian_name in cls.RUSSIAN_TO_TECH:
            return cls.RUSSIAN_TO_TECH[russian_name]
        
        
        # Проверяем ID поля
        if russian_name.startswith('ID '):
            base_russian = russian_name[3:]  
            # Ищем в значениях русского словаря
            for tech, rus in cls.TECH_TO_RUSSIAN.items():
                if rus.lower() == base_russian.lower():
                    return f"{tech.split('_')[0] if '_' in tech else tech}_id"
        
        return russian_name.replace(' ', '_').lower()

translator = ColumnTranslator()