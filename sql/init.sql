-- Schema and seed data for the Mebel State inventory management system
-- Designed for PostgreSQL 14+

BEGIN;

DROP TABLE IF EXISTS sales_order_items CASCADE;
DROP TABLE IF EXISTS sales_orders CASCADE;
DROP TABLE IF EXISTS inventory_movements CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS clients CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS categories CASCADE;

CREATE TABLE categories (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR(80) NOT NULL UNIQUE,
    description     TEXT,
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE suppliers (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR(120) NOT NULL,
    contact_name    VARCHAR(120),
    contact_email   VARCHAR(120),
    contact_phone   VARCHAR(40),
    address_line1   VARCHAR(160),
    address_line2   VARCHAR(160),
    city            VARCHAR(80),
    region          VARCHAR(80),
    postal_code     VARCHAR(20),
    country         VARCHAR(80),
    notes           TEXT,
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE clients (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR(160) NOT NULL,
    contact_person  VARCHAR(160),
    email           VARCHAR(160),
    phone           VARCHAR(40),
    city            VARCHAR(80),
    address_line1   VARCHAR(160),
    address_line2   VARCHAR(160),
    notes           TEXT,
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE users (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username        VARCHAR(80) NOT NULL UNIQUE,
    full_name       VARCHAR(160) NOT NULL,
    password_hash   VARCHAR(128) NOT NULL,
    role            VARCHAR(40) NOT NULL CHECK (role IN ('admin', 'sales_manager')),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE products (
    id                  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku                 VARCHAR(40) NOT NULL UNIQUE,
    name                VARCHAR(160) NOT NULL,
    category_id         INTEGER NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    supplier_id         INTEGER REFERENCES suppliers(id) ON DELETE SET NULL,
    cost_price          NUMERIC(12,2) NOT NULL,
    retail_price        NUMERIC(12,2) NOT NULL,
    stock_quantity      INTEGER NOT NULL DEFAULT 0,
    min_stock_level     INTEGER NOT NULL DEFAULT 0,
    status              VARCHAR(40) NOT NULL DEFAULT 'active',
    color               VARCHAR(60),
    material            VARCHAR(120),
    dimensions          VARCHAR(160),
    description         TEXT,
    created_at          TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_supplier ON products(supplier_id);

CREATE TABLE inventory_movements (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id      INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    movement_type   VARCHAR(20) NOT NULL CHECK (movement_type IN ('stock_in', 'stock_out', 'adjustment')),
    quantity_change INTEGER NOT NULL,
    reference       VARCHAR(120),
    note            TEXT,
    performed_by    VARCHAR(120),
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_movements_product ON inventory_movements(product_id);

CREATE TABLE sales_orders (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_number    VARCHAR(40) NOT NULL UNIQUE,
    client_id       INTEGER REFERENCES clients(id) ON DELETE SET NULL,
    customer_name   VARCHAR(160) NOT NULL,
    status          VARCHAR(40) NOT NULL DEFAULT 'pending',
    order_date      DATE NOT NULL DEFAULT CURRENT_DATE,
    fulfilled_date  DATE,
    total_amount    NUMERIC(12,2) NOT NULL DEFAULT 0,
    delivery_address TEXT,
    notes           TEXT,
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE sales_order_items (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id        INTEGER NOT NULL REFERENCES sales_orders(id) ON DELETE CASCADE,
    product_id      INTEGER NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    quantity        INTEGER NOT NULL,
    unit_price      NUMERIC(12,2) NOT NULL,
    discount_pct    NUMERIC(5,2) NOT NULL DEFAULT 0
);

CREATE INDEX idx_order_items_order ON sales_order_items(order_id);
CREATE INDEX idx_order_items_product ON sales_order_items(product_id);

INSERT INTO categories (name, description) VALUES
    ('Диваны', 'Мягкая мебель для гостиной'),
    ('Столы', 'Обеденные и журнальные столы'),
    ('Стулья', 'Стулья и табуреты для дома и офиса'),
    ('Спальни', 'Кровати, тумбы и шкафы для спальни'),
    ('Хранение', 'Шкафы, комоды и системы хранения');

INSERT INTO suppliers (name, contact_name, contact_email, contact_phone, city, region, country, notes) VALUES
    ('Nordic Woodworks', 'Ирина Лебедева', 'sales@nordicwoodworks.ru', '+7 495 123-45-67', 'Москва', 'Московская область', 'Россия', 'Специализация на скандинавском дизайне'),
    ('Urban Loft Studios', 'Михаил Горин', 'm.gorin@urbanloft.pro', '+7 812 987-65-43', 'Санкт-Петербург', 'Ленинградская область', 'Россия', 'Поставки малых партий дизайнерской мебели'),
    ('EcoForm', 'Светлана Ким', 'contact@ecoform.ru', '+7 383 456-78-90', 'Новосибирск', 'Новосибирская область', 'Россия', 'Экоматериалы и быстрая доставка'),
    ('Napoli Design', 'Антонио Росси', 'antonio@napolidesign.it', '+39 081 432-11-22', 'Неаполь', 'Кампания', 'Италия', 'Премиум линейка для VIP клиентов'),
    ('FormFactory', 'Евгений Сорокин', 'partners@formfactory.ru', '+7 343 321-00-77', 'Екатеринбург', 'Свердловская область', 'Россия', 'Гибкие условия для региональных дилеров');

INSERT INTO clients (name, contact_person, email, phone, city, address_line1, notes) VALUES
    ('ООО «Сканди Интириор»', 'Екатерина Смирнова', 'info@scandi-interior.ru', '+7 495 200-33-44', 'Москва', 'ул. Петра Алексеева, 10', 'Шоурум скандинавской мебели'),
    ('Анна Котова', 'Анна Котова', 'anna.kotova@example.com', '+7 916 555-77-22', 'Мытищи', 'ул. Шоссейная, 3', 'Частный клиент'),
    ('Cloud Cafe', 'Петр Романов', 'p.romanov@cloudcafe.ru', '+7 812 450-66-11', 'Санкт-Петербург', 'Невский проспект, 120', 'Сеть кофеен в стиле loft'),
    ('Design Loft', 'Татьяна Гаврилова', 'tan.loft@dloft.ru', '+7 921 700-11-22', 'Санкт-Петербург', 'ул. Ломоносова, 5', 'Регулярный оптовый клиент');

INSERT INTO users (username, full_name, password_hash, role) VALUES
    ('admin', 'Администратор системы', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin'),
    ('manager', 'Менеджер по продажам', '866485796cfa8d7c0cf7111640205b83076433547577511d81f8030ae99ecea5', 'sales_manager');

INSERT INTO products (sku, name, category_id, supplier_id, cost_price, retail_price, stock_quantity, min_stock_level, status, color, material, dimensions, description) VALUES
    ('SF-001', 'Диван «Nordic Calm»', 1, 1, 42000, 64990, 12, 3, 'active', 'Графитовый', 'Массив ясеня, хлопок', '220x95x85 см', 'Минималистичный диван в скандинавском стиле'),
    ('SF-002', 'Диван «Urban Loft»', 1, 2, 38000, 58990, 9, 2, 'active', 'Темно-синий', 'Металл, микрофибра', '210x90x80 см', 'Идеален для современных интерьеров'),
    ('TB-101', 'Обеденный стол «Aurora»', 2, 3, 28000, 44990, 7, 2, 'active', 'Светлый дуб', 'Массив дуба, сталь', '180x90x76 см', 'Прочный стол с натуральной текстурой'),
    ('CH-050', 'Стул «Cloud Comfort»', 3, 1, 6500, 10990, 35, 10, 'active', 'Бежевый', 'Дерево, шерсть', '50x55x88 см', 'Эргономичная посадка и мягкая обивка'),
    ('BD-310', 'Кровать «Levante» 180 см', 4, 4, 54000, 84990, 5, 1, 'active', 'Молочный', 'МДФ, натуральный шпон', '210x190x120 см', 'Итальянский дизайн с мягким изголовьем'),
    ('ST-204', 'Комод «Storage Pro»', 5, 5, 23000, 38990, 14, 4, 'active', 'Темный орех', 'ЛДСП, алюминий', '120x45x95 см', 'Система хранения с плавным доводом'),
    ('TB-202', 'Журнальный стол «Orbit»', 2, 2, 12000, 21990, 18, 4, 'active', 'Черный', 'Металл, стекло', '90x50x42 см', 'Лаконичный столик с матовым покрытием'),
    ('CH-080', 'Барный стул «Skyline»', 3, 3, 7200, 11990, 22, 6, 'active', 'Серый', 'Металл, экокожа', '45x45x105 см', 'Регулируемая высота и опора для ног'),
    ('ST-330', 'Система хранения «ModulAir»', 5, 5, 47000, 74990, 4, 1, 'active', 'Белый', 'Алюминий, стекло', '240x45x220 см', 'Модульная система с подсветкой'),
    ('BD-150', 'Тумба прикроватная «Luna»', 4, 1, 8200, 13990, 16, 5, 'active', 'Ночной синий', 'Массив сосны, стекло', '55x40x50 см', 'Компактная тумба с индуктивной зарядкой');

INSERT INTO inventory_movements (product_id, movement_type, quantity_change, reference, note, performed_by) VALUES
    (1, 'stock_in', 12, 'PR-2024-001', 'Поступление от Nordic Woodworks', 'Склад №1'),
    (2, 'stock_in', 9, 'PR-2024-002', 'Поступление Urban Loft Studios', 'Склад №1'),
    (3, 'stock_in', 7, 'PR-2024-003', 'Поступление EcoForm', 'Склад №2'),
    (4, 'stock_in', 35, 'PR-2024-004', 'Партия стульев', 'Склад №1'),
    (5, 'stock_in', 5, 'PR-2024-005', 'Premium поставка Napoli Design', 'Склад №3'),
    (6, 'stock_in', 14, 'PR-2024-006', 'Пополнение системы Storage Pro', 'Склад №1'),
    (7, 'stock_in', 18, 'PR-2024-007', 'Журнальные столы Orbit', 'Склад №2'),
    (8, 'stock_in', 22, 'PR-2024-008', 'Барные стулья Skyline', 'Склад №2'),
    (9, 'stock_in', 4, 'PR-2024-009', 'ModulAir премиум', 'Склад №3'),
    (10,'stock_in', 16, 'PR-2024-010', 'Тумбы Luna', 'Склад №1'),
    (1, 'stock_out', -2, 'SO-2024-001', 'Заказ клиента на 2 дивана', 'Отдел продаж'),
    (3, 'stock_out', -1, 'SO-2024-002', 'Продажа стола Aurora', 'Отдел продаж'),
    (4, 'stock_out', -4, 'SO-2024-003', 'Поставка ресторану Cloud Cafe', 'B2B отдел'),
    (6, 'adjustment', 1, 'ADJ-2024-001', 'Корректировка после инвентаризации', 'Склад №1');

INSERT INTO sales_orders (order_number, client_id, customer_name, status, order_date, fulfilled_date, total_amount, delivery_address, notes) VALUES
    ('SO-2024-001', 1, 'ООО «Сканди Интириор»', 'fulfilled', '2024-02-14', '2024-02-18', 129980, 'Москва, ул. Петра Алексеева, 10', 'Комплексный заказ для шоурума'),
    ('SO-2024-002', 2, 'Анна Котова', 'fulfilled', '2024-03-02', '2024-03-05', 44990, 'Мытищи, ул. Шоссейная, 3', 'Индивидуальный проект кухни-гостиной'),
    ('SO-2024-003', 3, 'Cloud Cafe', 'processing', '2024-03-22', NULL, 69940, 'Санкт-Петербург, Невский проспект, 120', 'Поставка для сети кофеен');

INSERT INTO sales_order_items (order_id, product_id, quantity, unit_price, discount_pct) VALUES
    (1, 1, 2, 64990, 0),
    (2, 3, 1, 44990, 5),
    (3, 4, 6, 10990, 12);

COMMIT;
