import psycopg2
from psycopg2 import sql
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Database:
    def __init__(self, host, database, user, password, port=5432):
        try:
            self.connection = psycopg2.connect(
                host=host,
                database=database,
                user=user,
                password=password,
                port=port
            )
            logger.info("✅ Успешное подключение к БД")
        except Exception as e:
            logger.error(f"❌ Ошибка подключения: {e}")
            raise
    
    def get_all_tables(self):
        """Получить список всех таблиц"""
        tables = [
            'employees', 'warehouses', 'positions', 'warehouse_staff',
            'products', 'income_invoices', 'income_invoice_items',
            'outcome_invoices', 'outcome_invoice_items'
        ]
        return tables
    
    def get_views(self):
        """Получить список всех представлений"""
        views = [
            'balance_stock', 'revenue_report', 'profit_report',
            'employee_info', 'staff_summary'
        ]
        return views
    
    def get_table_data(self, table_name, limit=100):
        """Получить данные из таблицы"""
        query = "SELECT * FROM {} LIMIT %s".format(table_name)
        return self.execute_query(query, (limit,))
    
    def get_table_columns(self, table_name):
        """Получить названия колонок таблицы"""
        query = """
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = %s 
            ORDER BY ordinal_position
        """
        result = self.execute_query(query, (table_name,))
        return [col[0] for col in result] if result else []
    
    def execute_query(self, query, params=None):
        """Выполнить SQL запрос"""
        try:
            with self.connection.cursor() as cursor:
                if params is not None:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                # Проверяем является ли запрос SELECT
                query_upper = str(query).upper().strip()
                if query_upper.startswith('SELECT') or query_upper.startswith('WITH'):
                    return cursor.fetchall()
                else:
                    self.connection.commit()
                    return True
                    
        except Exception as e:
            logger.error(f"Ошибка запроса: {e}")
            logger.error(f"Запрос: {query}")
            logger.error(f"Параметры: {params}")
            self.connection.rollback()
            return None
    
    def search_in_table(self, table_name, column, value):
        """Поиск по таблице"""
        query = "SELECT * FROM {} WHERE {}::text ILIKE %s".format(table_name, column)
        return self.execute_query(query, (f'%{value}%',))
    
    def insert_record(self, table_name, data):
        """Вставить новую запись"""
        columns = list(data.keys())
        values = list(data.values())
        placeholders = ', '.join(['%s'] * len(values))
        
        query = "INSERT INTO {} ({}) VALUES ({})".format(
            table_name,
            ', '.join(columns),
            placeholders
        )
        return self.execute_query(query, values)
    
    def update_record(self, table_name, primary_key, key_value, data):
        """Обновить запись (исключая первичный ключ из обновления)"""
        set_parts = []
        values = []
        
        for col, val in data.items():
            # Исключаем первичный ключ из обновления
            if col == primary_key:
                continue
                
            set_parts.append(f"{col} = %s")
            values.append(val)
        
        # Добавляем значение ключа для WHERE
        values.append(key_value)
        
        query = "UPDATE {} SET {} WHERE {} = %s".format(
            table_name,
            ', '.join(set_parts),
            primary_key
        )
        return self.execute_query(query, values)
    
    def delete_record(self, table_name, primary_key, key_value):
        """Удалить запись"""
        query = "DELETE FROM {} WHERE {} = %s".format(table_name, primary_key)
        return self.execute_query(query, (key_value,))
    
    def test_connection(self):
        """Тест подключения к БД"""
        try:
            result = self.execute_query("SELECT 1 as test")
            return result is not None and result[0][0] == 1
        except Exception as e:
            logger.error(f"Тест подключения не пройден: {e}")
            return False
    
    def close(self):
        """Закрыть соединение"""
        if self.connection:
            self.connection.close()

    
    def get_primary_key(self, table_name):
        """Получить первичный ключ таблицы"""
        try:
            # Для таблицы warehouse_staff возвращаем составной ключ
            if table_name == 'warehouse_staff':
                return ['warehouse_id', 'employee_inn'] 
            
            query = """
                SELECT kcu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                    ON tc.constraint_name = kcu.constraint_name
                    AND tc.table_schema = kcu.table_schema
                WHERE tc.constraint_type = 'PRIMARY KEY'
                    AND tc.table_name = %s
                    AND tc.table_schema = 'public'
            """
            result = self.execute_query(query, (table_name,))
        
            if result and len(result) > 0:
                return result[0][0]
            else:
                # Альтернативный запрос
                return self.get_primary_key_alternative(table_name)
            
        except Exception as e:
            logger.error(f"Ошибка при получении первичного ключа: {e}")
            return self.get_primary_key_alternative(table_name)

    def get_primary_key_alternative(self, table_name):
        """Альтернативный способ определения первичного ключа"""
        common_primary_keys = {
            'employees': 'inn',
            'warehouses': 'warehouse_id', 
            'positions': 'position_id',
            'warehouse_staff': ['warehouse_id', 'employee_inn'],
            'products': 'product_id',
            'income_invoices': 'invoice_id',
            'income_invoice_items': 'item_id',
            'outcome_invoices': 'invoice_id',
            'outcome_invoice_items': 'item_id'
        }
        
        return common_primary_keys.get(table_name, 'id')
    
    def delete_composite_record(self, table_name, key_columns, key_values):
        """Удаляет запись с составным первичным ключом"""
        try:
            if len(key_columns) != len(key_values):
                raise ValueError("Количество ключевых столбцов и значений не совпадает")
            
            conditions = []
            params = []
            
            for i, column in enumerate(key_columns):
                conditions.append(f"{column} = %s")
                params.append(key_values[i])
            
            where_clause = " AND ".join(conditions)
            query = f"DELETE FROM {table_name} WHERE {where_clause}"
            
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                self.connection.commit()
                return True
                    
        except Exception as e:
            logger.error(f"Ошибка удаления записи: {e}")
            logger.error(f"Запрос: DELETE FROM {table_name} WHERE ...")
            logger.error(f"Параметры: {params}")
            self.connection.rollback()
            return False