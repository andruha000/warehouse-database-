-- таблица сотрудники 
CREATE TABLE employees (
    inn VARCHAR(12) PRIMARY KEY CHECK (char_length(inn) = 12),
    full_name VARCHAR(100) NOT NULL,
    birth_date DATE NOT NULL,
    hire_date DATE DEFAULT CURRENT_DATE,
    phone VARCHAR(20),
    email VARCHAR(100) UNIQUE,
    CHECK (birth_date <= CURRENT_DATE - INTERVAL '18 years')
);

-- таблица склады
CREATE TABLE warehouses (
    warehouse_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    manager_inn VARCHAR(12) NOT NULL,
    address TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (manager_inn) REFERENCES employees(inn) ON DELETE CASCADE
);

-- таблица должности
CREATE TABLE positions (
    position_id SERIAL PRIMARY KEY,
    position_name VARCHAR(50) NOT NULL UNIQUE,
    salary_range_min DECIMAL(10,2) NOT NULL,
    salary_range_max DECIMAL(10,2) NOT NULL,
    responsibilities TEXT,
    is_warehouse_manager BOOLEAN DEFAULT FALSE,
    CHECK (salary_range_max >= salary_range_min)
);

CREATE UNIQUE INDEX unique_warehouse_manager 
ON positions (is_warehouse_manager) 
WHERE is_warehouse_manager = TRUE;

-- таблица персонал
CREATE TABLE warehouse_staff (
    warehouse_id INTEGER NOT NULL,
    employee_inn VARCHAR(12) NOT NULL,
    position_id INTEGER NOT NULL,
    hire_date DATE DEFAULT CURRENT_DATE,
    salary DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (warehouse_id, employee_inn),
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id) ON DELETE CASCADE,
    FOREIGN KEY (employee_inn) REFERENCES employees(inn) ON DELETE CASCADE,
    FOREIGN KEY (position_id) REFERENCES positions(position_id),
    CHECK (salary > 0)
);

-- Таблица товаров
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    description TEXT,
    unit VARCHAR(20) DEFAULT 'шт.',
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Накладная прихода
CREATE TABLE income_invoices (
    invoice_id SERIAL PRIMARY KEY,
    warehouse_id INTEGER NOT NULL,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    invoice_date DATE DEFAULT CURRENT_DATE,
    supplier_name VARCHAR(100) NOT NULL,
    total_amount DECIMAL(15,2) DEFAULT 0,
    received_by_inn VARCHAR(12),
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
    FOREIGN KEY (received_by_inn) REFERENCES employees(inn)
);

-- Таблица прихода
CREATE TABLE income_invoice_items (
    item_id SERIAL PRIMARY KEY,
    invoice_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    nomenclature_number VARCHAR(100) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES income_invoices(invoice_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    CHECK (quantity > 0),
    CHECK (unit_price >= 0)
);

-- Накладная расхода
CREATE TABLE outcome_invoices (
    invoice_id SERIAL PRIMARY KEY,
    warehouse_id INTEGER NOT NULL,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    invoice_date DATE DEFAULT CURRENT_DATE,
    customer_name VARCHAR(100) NOT NULL,
    total_amount DECIMAL(15,2) DEFAULT 0,
    issued_by_inn VARCHAR(12),
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
    FOREIGN KEY (issued_by_inn) REFERENCES employees(inn)
);

-- Таблица расходов
CREATE TABLE outcome_invoice_items (
    item_id SERIAL PRIMARY KEY,
    invoice_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    nomenclature_number VARCHAR(100) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES outcome_invoices(invoice_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    CHECK (quantity > 0),
    CHECK (unit_price >= 0)
);

-- индексы 
CREATE INDEX idx_income_items_product ON income_invoice_items(product_id);
CREATE INDEX idx_outcome_items_product ON outcome_invoice_items(product_id);
CREATE INDEX idx_income_invoices_warehouse ON income_invoices(warehouse_id);
CREATE INDEX idx_outcome_invoices_warehouse ON outcome_invoices(warehouse_id);
CREATE INDEX idx_staff_warehouse ON warehouse_staff(warehouse_id);
CREATE INDEX idx_staff_employee ON warehouse_staff(employee_inn);
CREATE INDEX idx_products_name ON products(product_name);

-- проекции (VIEWs)

-- Проекция остатков
CREATE VIEW balance_stock AS
SELECT 
    warehouse_id,
    product_id, 
    SUM(income) - SUM(outcome) as balance
FROM (
    -- из прихода
    SELECT 
        i.warehouse_id,
        ii.product_id,
        ii.quantity as income,
        0 as outcome
    FROM income_invoice_items ii
    JOIN income_invoices i ON ii.invoice_id = i.invoice_id
    
    UNION ALL
    -- из расхода
    SELECT 
        o.warehouse_id,
        oi.product_id, 
        0 as income,
        oi.quantity as outcome
    FROM outcome_invoice_items oi
    JOIN outcome_invoices o ON oi.invoice_id = o.invoice_id
) stock_movements
GROUP BY warehouse_id, product_id;

-- Проекция выручки
CREATE VIEW revenue_report AS
SELECT 
    w.name as склад,
    p.product_name as товар,
    p.unit as единица_измерения,
    SUM(oi.quantity) as проданное_количество,
    SUM(oi.quantity * oi.unit_price) as общая_выручка
FROM outcome_invoice_items oi
JOIN outcome_invoices o ON oi.invoice_id = o.invoice_id
JOIN products p ON oi.product_id = p.product_id
JOIN warehouses w ON o.warehouse_id = w.warehouse_id
GROUP BY w.name, p.product_name, p.unit
HAVING SUM(oi.quantity) > 0;

-- Проекция прибыли
CREATE VIEW profit_report AS
WITH purchase_prices AS (
    SELECT product_id, AVG(unit_price) as avg_purchase_price
    FROM income_invoice_items GROUP BY product_id
)
SELECT 
    w.name as склад,
    p.product_name as товар,
    SUM(oi.quantity) as проданное_количество,
    SUM(oi.quantity * oi.unit_price) as выручка,
    SUM(oi.quantity * pp.avg_purchase_price) as себестоимость,
    SUM(oi.quantity * (oi.unit_price - pp.avg_purchase_price)) as прибыль
FROM outcome_invoice_items oi
JOIN outcome_invoices o ON oi.invoice_id = o.invoice_id
JOIN products p ON oi.product_id = p.product_id
JOIN warehouses w ON o.warehouse_id = w.warehouse_id
JOIN purchase_prices pp ON oi.product_id = pp.product_id
GROUP BY w.name, p.product_name
HAVING SUM(oi.quantity) > 0;

-- проекция эффективность сотрудников
CREATE VIEW employee_efficiency AS
SELECT 
    e.full_name as сотрудник,
    p.position_name as должность,
    w.name as склад,
    ws.salary as зарплата,
    COUNT(DISTINCT oi.invoice_id) as колво_оформленных_продаж,
    COALESCE(SUM(oii.quantity * oii.unit_price), 0) as общая_выручка,
    CASE 
        WHEN ws.salary > 0 
        THEN ROUND(COALESCE(SUM(oii.quantity * oii.unit_price), 0) / ws.salary, 2)
        ELSE 0
    END as эффективность
FROM employees e
JOIN warehouse_staff ws ON e.inn = ws.employee_inn
JOIN positions p ON ws.position_id = p.position_id
JOIN warehouses w ON ws.warehouse_id = w.warehouse_id
LEFT JOIN outcome_invoices oi ON e.inn = oi.issued_by_inn
LEFT JOIN outcome_invoice_items oii ON oi.invoice_id = oii.invoice_id
GROUP BY e.full_name, p.position_name, w.name, ws.salary;

-- проекция сотрудники 
CREATE VIEW employee_info AS
SELECT 
    inn,
    full_name as фио,
    EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date)) as возраст,
    phone as телефон,
    email as почта
FROM employees
WHERE hire_date IS NOT NULL;

-- проекция персонал
CREATE VIEW staff_summary AS
SELECT 
    warehouse_id as склад,
    COUNT(employee_inn) as количество_сотрудников,
    AVG(salary) as средняя_зарплата,
    MIN(salary) as мин_зарплата,
    MAX(salary) as макс_зарплата
FROM warehouse_staff
GROUP BY warehouse_id
HAVING COUNT(employee_inn) > 0;

-- триггеры

-- каскад при смене заведующего 
CREATE OR REPLACE FUNCTION update_warehouse_manager()
RETURNS TRIGGER AS $$
DECLARE
    manager_position_id INTEGER;
BEGIN
    -- Находим ID должности заведующего складом
    SELECT position_id INTO manager_position_id 
    FROM positions 
    WHERE is_warehouse_manager = TRUE;
    
    -- Удаляем старого заведующего
    DELETE FROM warehouse_staff 
    WHERE warehouse_id = NEW.warehouse_id 
      AND position_id = manager_position_id;
    
    -- Добавляем нового заведующего
    INSERT INTO warehouse_staff (warehouse_id, employee_inn, position_id, hire_date, salary)
    VALUES (NEW.warehouse_id, NEW.manager_inn, manager_position_id, CURRENT_DATE, 100000);
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_warehouse_manager_update
    AFTER UPDATE ON warehouses
    FOR EACH ROW
    EXECUTE FUNCTION update_warehouse_manager();


-- каскад при добавлении заведующего при создании склада
CREATE OR REPLACE FUNCTION add_manager_to_new_warehouse()
RETURNS TRIGGER AS $$
DECLARE
    manager_position_id INTEGER;
BEGIN
    -- Находим ID должности заведующего складом
    SELECT position_id INTO manager_position_id 
    FROM positions 
    WHERE is_warehouse_manager = TRUE;
    
    -- Автоматически добавляем заведующего в штат нового склада
    INSERT INTO warehouse_staff (warehouse_id, employee_inn, position_id, hire_date, salary)
    VALUES (NEW.warehouse_id, NEW.manager_inn, manager_position_id, CURRENT_DATE, 100000);
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_warehouse_insert
    AFTER INSERT ON warehouses
    FOR EACH ROW
    EXECUTE FUNCTION add_manager_to_new_warehouse();

-- триггер для проверки положительного остатка на балансе
CREATE OR REPLACE FUNCTION check_stock_balance()
RETURNS TRIGGER AS $$
DECLARE
    current_balance INTEGER;
    warehouse_id_val INTEGER;
BEGIN
    -- Получаем warehouse_id из расходной накладной
    SELECT warehouse_id INTO warehouse_id_val 
    FROM outcome_invoices 
    WHERE invoice_id = NEW.invoice_id;
    
    -- Рассчитываем текущий остаток товара на складе
    SELECT COALESCE(SUM(income) - SUM(outcome), 0) INTO current_balance
    FROM (
        -- Приходы
        SELECT i.warehouse_id, ii.product_id, ii.quantity as income, 0 as outcome
        FROM income_invoice_items ii
        JOIN income_invoices i ON ii.invoice_id = i.invoice_id
        WHERE i.warehouse_id = warehouse_id_val AND ii.product_id = NEW.product_id
        
        UNION ALL
        
        -- Расходы
        SELECT o.warehouse_id, oi.product_id, 0 as income, oi.quantity as outcome
        FROM outcome_invoice_items oi
        JOIN outcome_invoices o ON oi.invoice_id = o.invoice_id
        WHERE o.warehouse_id = warehouse_id_val AND oi.product_id = NEW.product_id
    ) stock_movements;
    
    -- Проверяем что остатка достаточно
    IF current_balance < NEW.quantity THEN
        RAISE EXCEPTION 'Недостаточно товара на складе. Товар: %, Доступно: %, Запрошено: %', 
            NEW.product_id, current_balance, NEW.quantity;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_check_stock_balance
    BEFORE INSERT OR UPDATE ON outcome_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION check_stock_balance();

-- триггер для обновления общей суммы приходной
CREATE OR REPLACE FUNCTION update_income_invoice_total()
RETURNS TRIGGER AS $$
BEGIN
    -- Пересчитываем общую сумму приходной накладной
    UPDATE income_invoices 
    SET total_amount = (
        SELECT COALESCE(SUM(quantity * unit_price), 0)
        FROM income_invoice_items 
        WHERE invoice_id = COALESCE(NEW.invoice_id, OLD.invoice_id)
    )
    WHERE invoice_id = COALESCE(NEW.invoice_id, OLD.invoice_id);
    
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_income_items_insert
    AFTER INSERT ON income_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_income_invoice_total();

CREATE TRIGGER trg_income_items_update
    AFTER UPDATE ON income_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_income_invoice_total();

CREATE TRIGGER trg_income_items_delete
    AFTER DELETE ON income_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_income_invoice_total();

-- триггер для обновления общей суммы расходной
CREATE OR REPLACE FUNCTION update_outcome_invoice_total()
RETURNS TRIGGER AS $$
BEGIN
    -- Пересчитываем общую сумму расходной накладной
    UPDATE outcome_invoices 
    SET total_amount = (
        SELECT COALESCE(SUM(quantity * unit_price), 0)
        FROM outcome_invoice_items 
        WHERE invoice_id = COALESCE(NEW.invoice_id, OLD.invoice_id)
    )
    WHERE invoice_id = COALESCE(NEW.invoice_id, OLD.invoice_id);
    
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_outcome_items_insert
    AFTER INSERT ON outcome_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_outcome_invoice_total();

CREATE TRIGGER trg_outcome_items_update
    AFTER UPDATE ON outcome_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_outcome_invoice_total();

CREATE TRIGGER trg_outcome_items_delete
    AFTER DELETE ON outcome_invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_outcome_invoice_total();


-- разрешаем добавление заведующего только если он соответствует warehouses
CREATE OR REPLACE FUNCTION prevent_manager_in_staff()
RETURNS TRIGGER AS $$
DECLARE
    is_manager_position BOOLEAN;
BEGIN
    -- Проверяем, является ли должность заведующей
    SELECT is_warehouse_manager INTO is_manager_position 
    FROM positions 
    WHERE position_id = NEW.position_id;
    
    -- Если это должность заведующего, проверяем соответствие с основной таблицей
    IF is_manager_position THEN
        IF NOT EXISTS (
            SELECT 1 FROM warehouses 
            WHERE warehouse_id = NEW.warehouse_id 
            AND manager_inn = NEW.employee_inn
        ) THEN
            RAISE EXCEPTION 'Заведующего нельзя добавить/изменить через персонал. Используйте таблицу warehouses.manager_inn';
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_prevent_manager_in_staff
    BEFORE INSERT OR UPDATE ON warehouse_staff
    FOR EACH ROW
    EXECUTE FUNCTION prevent_manager_in_staff();

-- Триггерная функция для проверки изменения должности руководящего сотрудника
CREATE OR REPLACE FUNCTION prevent_manager_position_change()
RETURNS TRIGGER AS $$
DECLARE
    old_is_manager BOOLEAN;
    new_is_manager BOOLEAN;
    warehouse_count INTEGER;
    warehouse_name VARCHAR(100);
BEGIN
    -- Проверяем, является ли старая должность руководящей
    SELECT is_warehouse_manager INTO old_is_manager 
    FROM positions 
    WHERE position_id = OLD.position_id;
    
    -- Проверяем, является ли новая должность руководящей
    SELECT is_warehouse_manager INTO new_is_manager 
    FROM positions 
    WHERE position_id = NEW.position_id;
    
    -- Если сотрудник был на руководящей должности, но пытаются изменить его должность
    IF old_is_manager AND NEW.position_id != OLD.position_id THEN
        -- Получаем информацию о складе, которым он управляет
        SELECT COUNT(*), STRING_AGG(w.name, ', ') 
        INTO warehouse_count, warehouse_name
        FROM warehouses w
        WHERE w.manager_inn = NEW.employee_inn;
        
        IF warehouse_count > 0 THEN
            RAISE EXCEPTION 
                'Невозможно изменить должность заведующего складом. 
                 Сотрудник % управляет складом(ами): %. 
                 Сначала назначьте нового заведующего через таблицу warehouses.',
                NEW.employee_inn, warehouse_name;
        END IF;
    END IF;
    
    -- Если сотрудник пытается стать заведующим через изменение должности в warehouse_staff
    IF NOT old_is_manager AND new_is_manager THEN
        RAISE EXCEPTION 
            'Невозможно назначить заведующего через изменение должности в таблице warehouse_staff. 
             Используйте таблицу warehouses.manager_inn для назначения заведующего складом.';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Создаем триггер для таблицы warehouse_staff
CREATE TRIGGER trg_prevent_manager_position_change
    BEFORE UPDATE OF position_id ON warehouse_staff
    FOR EACH ROW
    EXECUTE FUNCTION prevent_manager_position_change();

-- Триггерная функция для предотвращения удаления действующего заведующего
CREATE OR REPLACE FUNCTION prevent_active_manager_deletion()
RETURNS TRIGGER AS $$
DECLARE
    is_manager_position BOOLEAN;
    is_current_manager BOOLEAN;
    warehouse_name VARCHAR(100);
BEGIN
    -- Проверяем, является ли должность руководящей
    SELECT is_warehouse_manager INTO is_manager_position 
    FROM positions 
    WHERE position_id = OLD.position_id;
    
    -- Если это не руководящая должность, разрешаем удаление
    IF NOT is_manager_position THEN
        RETURN OLD;
    END IF;
    
    -- Проверяем, является ли сотрудник текущим заведующим в таблице warehouses
    SELECT EXISTS (
        SELECT 1 
        FROM warehouses w
        WHERE w.manager_inn = OLD.employee_inn
          AND w.warehouse_id = OLD.warehouse_id
    ) INTO is_current_manager;
    
    -- Если сотрудник все еще числится заведующим этого склада, запрещаем удаление
    IF is_current_manager THEN
        -- Получаем название склада для сообщения об ошибке
        SELECT name INTO warehouse_name
        FROM warehouses 
        WHERE warehouse_id = OLD.warehouse_id;
        
        RAISE EXCEPTION 
            'Невозможно удалить действующего заведующего склада. 
             Сотрудник % является заведующим склада "%" (ID: %). 
             Сначала назначьте нового заведующего через таблицу warehouses.',
            OLD.employee_inn, warehouse_name, OLD.warehouse_id;
    END IF;
    
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

-- Создаем триггер для таблицы warehouse_staff
CREATE TRIGGER trg_prevent_active_manager_deletion
    BEFORE DELETE ON warehouse_staff
    FOR EACH ROW
    EXECUTE FUNCTION prevent_active_manager_deletion();


-- Триггерная функция для проверки сотрудника при создании/изменении приходной накладной
CREATE OR REPLACE FUNCTION check_income_invoice_employee()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.received_by_inn IS NULL THEN
        RETURN NEW;
    END IF;
    
    -- Проверяем, является ли сотрудник сотрудником указанного склада
    IF NOT EXISTS (
        SELECT 1 
        FROM warehouse_staff ws
        WHERE ws.warehouse_id = NEW.warehouse_id 
          AND ws.employee_inn = NEW.received_by_inn
    ) THEN
        RAISE EXCEPTION 
            'Сотрудник с ИНН % не является сотрудником склада ID %', 
            NEW.received_by_inn, NEW.warehouse_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Триггерная функция для проверки сотрудника при создании/изменении расходной накладной
CREATE OR REPLACE FUNCTION check_outcome_invoice_employee()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.issued_by_inn IS NULL THEN
        RETURN NEW;
    END IF;
    
    -- Проверяем, является ли сотрудник сотрудником указанного склада
    IF NOT EXISTS (
        SELECT 1 
        FROM warehouse_staff ws
        WHERE ws.warehouse_id = NEW.warehouse_id 
          AND ws.employee_inn = NEW.issued_by_inn
    ) THEN
        RAISE EXCEPTION 
            'Сотрудник с ИНН % не является сотрудником склада ID %', 
            NEW.issued_by_inn, NEW.warehouse_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Создаем триггеры для приходных накладных
CREATE TRIGGER trg_check_income_invoice_employee
    BEFORE INSERT OR UPDATE ON income_invoices
    FOR EACH ROW
    EXECUTE FUNCTION check_income_invoice_employee();

-- Создаем триггеры для расходных накладных
CREATE TRIGGER trg_check_outcome_invoice_employee
    BEFORE INSERT OR UPDATE ON outcome_invoices
    FOR EACH ROW
    EXECUTE FUNCTION check_outcome_invoice_employee();