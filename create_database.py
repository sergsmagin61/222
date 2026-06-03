import mysql.connector
from config import DB_CONFIG, PROJECT_NAME
import openpyxl
import os

def create_database():
    conn = mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    cursor = conn.cursor()
    
    # Создаём БД
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
    cursor.execute(f"USE {DB_CONFIG['database']}")
    
    # 1. Роли пользователей
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS roles (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(50) UNIQUE NOT NULL
    )
    ''')
    
    # 2. Пользователи
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INT PRIMARY KEY AUTO_INCREMENT,
        login VARCHAR(100) UNIQUE NOT NULL,
        password VARCHAR(100) NOT NULL,
        role_id INT,
        full_name VARCHAR(200),
        phone VARCHAR(20),
        address VARCHAR(200),
        FOREIGN KEY (role_id) REFERENCES roles(id)
    )
    ''')
    
    # 3. Категории товаров
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS categories (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(150) UNIQUE NOT NULL
    )
    ''')
    
    # 4. Производители (издатели)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS manufacturers (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(200) UNIQUE NOT NULL
    )
    ''')
    
    # 5. Поставщики
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS suppliers (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(200) UNIQUE NOT NULL
    )
    ''')
    
    # 6. Товары
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INT PRIMARY KEY AUTO_INCREMENT,
        article VARCHAR(50) UNIQUE NOT NULL,
        name VARCHAR(255) NOT NULL,
        description TEXT,
        category_id INT,
        manufacturer_id INT,
        supplier_id INT,
        price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
        unit VARCHAR(20) DEFAULT 'шт.',
        quantity_in_stock INT NOT NULL DEFAULT 0 CHECK (quantity_in_stock >= 0),
        discount_percent DECIMAL(5,2) DEFAULT 0 CHECK (discount_percent BETWEEN 0 AND 100),
        image_path VARCHAR(500),
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
        FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id) ON DELETE SET NULL,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
    )
    ''')
    
    # 7. Статусы заказов
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS order_statuses (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(50) UNIQUE NOT NULL
    )
    ''')
    
    # 8. Пункты выдачи
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pickup_points (
        id INT PRIMARY KEY AUTO_INCREMENT,
        address VARCHAR(300) UNIQUE NOT NULL
    )
    ''')
    
    # 9. Заказы
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        id INT PRIMARY KEY AUTO_INCREMENT,
        user_id INT NOT NULL,
        order_date DATE NOT NULL,
        delivery_date DATE,
        pickup_point_id INT,
        status_id INT,
        pickup_code VARCHAR(20),
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id),
        FOREIGN KEY (status_id) REFERENCES order_statuses(id)
    )
    ''')
    
    # 10. Состав заказа
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS order_details (
        id INT PRIMARY KEY AUTO_INCREMENT,
        order_id INT NOT NULL,
        product_id INT NOT NULL,
        quantity INT NOT NULL CHECK (quantity > 0),
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT
    )
    ''')
    
    print("✅ Таблицы созданы")
    
    # Очищаем данные
    cursor.execute("DELETE FROM order_details")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM categories")
    cursor.execute("DELETE FROM manufacturers")
    cursor.execute("DELETE FROM suppliers")
    cursor.execute("DELETE FROM roles")
    cursor.execute("DELETE FROM order_statuses")
    cursor.execute("DELETE FROM pickup_points")
    
    # Заполняем роли
    roles = [('admin',), ('manager',), ('client',), ('guest',)]
    cursor.executemany("INSERT INTO roles (name) VALUES (%s)", roles)
    
    # Заполняем статусы заказов
    statuses = [('Новый',), ('Завершен',)]
    cursor.executemany("INSERT INTO order_statuses (name) VALUES (%s)", statuses)
    
    # Импортируем данные из Excel
    import_data(cursor)
    
    conn.commit()
    
    print("=" * 50)
    print(f"🎉 База данных для {PROJECT_NAME} создана!")
    print(f"📁 База данных: {DB_CONFIG['database']}")
    print("=" * 50)
    print("\n📋 ДЛЯ ВХОДА:")
    print("   Админ:    94d5ous@gmail.com / uzWC67")
    print("   Менеджер: ptec8ym@yahoo.com / LdNyos")
    print("   Клиент:   yzls62@outlook.com / JlFRCZ")
    print("   Гость:    нажмите 'Войти как гость'")
    
    conn.close()

def import_data(cursor):
    """Импорт данных из Excel файлов"""
    
    # 1. Импорт категорий из Tovar.xlsx
    try:
        wb = openpyxl.load_workbook('Tovar.xlsx')
        ws = wb.active
        categories = set()
        for row in range(2, ws.max_row + 1):
            cat = ws.cell(row, 7).value  # Категория товара
            if cat:
                categories.add(cat)
        for cat in categories:
            cursor.execute("INSERT INTO categories (name) VALUES (%s)", (cat,))
        print(f"   ✅ Импортировано {len(categories)} категорий")
    except Exception as e:
        print(f"   ⚠️ Ошибка импорта категорий: {e}")
    
    # 2. Импорт производителей и поставщиков
    try:
        wb = openpyxl.load_workbook('Tovar.xlsx')
        ws = wb.active
        manufacturers = set()
        suppliers = set()
        for row in range(2, ws.max_row + 1):
            manuf = ws.cell(row, 6).value  # Производитель
            supp = ws.cell(row, 5).value   # Поставщик
            if manuf:
                manufacturers.add(manuf)
            if supp:
                suppliers.add(supp)
        
        for m in manufacturers:
            cursor.execute("INSERT INTO manufacturers (name) VALUES (%s)", (m,))
        for s in suppliers:
            cursor.execute("INSERT INTO suppliers (name) VALUES (%s)", (s,))
        print(f"   ✅ Импортировано {len(manufacturers)} производителей, {len(suppliers)} поставщиков")
    except Exception as e:
        print(f"   ⚠️ Ошибка импорта: {e}")
    
    # 3. Импорт товаров
    try:
        wb = openpyxl.load_workbook('Tovar.xlsx')
        ws = wb.active
        
        # Получаем ID справочников
        cursor.execute("SELECT id, name FROM categories")
        cat_map = {name: id for id, name in cursor.fetchall()}
        cursor.execute("SELECT id, name FROM manufacturers")
        manuf_map = {name: id for id, name in cursor.fetchall()}
        cursor.execute("SELECT id, name FROM suppliers")
        supp_map = {name: id for id, name in cursor.fetchall()}
        
        count = 0
        for row in range(2, ws.max_row + 1):
            article = ws.cell(row, 1).value
            if not article:
                continue
            name = ws.cell(row, 2).value
            unit = ws.cell(row, 3).value or 'шт.'
            price = ws.cell(row, 4).value or 0
            supplier = ws.cell(row, 5).value
            manufacturer = ws.cell(row, 6).value
            category = ws.cell(row, 7).value
            discount = ws.cell(row, 8).value or 0
            quantity = ws.cell(row, 9).value or 0
            description = ws.cell(row, 10).value or ''
            image = ws.cell(row, 11).value  # 1.jpg, 2.jpg и т.д.
            
            cursor.execute('''
                INSERT INTO products 
                (article, name, description, category_id, manufacturer_id, supplier_id, 
                 price, unit, quantity_in_stock, discount_percent, image_path)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                article, name, description,
                cat_map.get(category), manuf_map.get(manufacturer), supp_map.get(supplier),
                price, unit, quantity, discount,
                f"images/{image}" if image and image != 'Фото' else None
            ))
            count += 1
        print(f"   ✅ Импортировано {count} товаров")
    except Exception as e:
        print(f"   ⚠️ Ошибка импорта товаров: {e}")
    
    # 4. Импорт пользователей
    try:
        wb = openpyxl.load_workbook('user_import.xlsx')
        ws = wb.active
        
        cursor.execute("SELECT id, name FROM roles")
        role_map = {name: id for id, name in cursor.fetchall()}
        
        count = 0
        for row in range(2, ws.max_row + 1):
            role_name = ws.cell(row, 1).value
            full_name = ws.cell(row, 2).value
            login = ws.cell(row, 3).value
            password = ws.cell(row, 4).value
            
            if role_name == 'Администратор':
                role = 'admin'
            elif role_name == 'Менеджер':
                role = 'manager'
            elif role_name == 'Авторизированный клиент':
                role = 'client'
            else:
                role = 'guest'
            
            cursor.execute('''
                INSERT INTO users (login, password, role_id, full_name, phone, address)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (login, password, role_map.get(role), full_name, '', ''))
            count += 1
        print(f"   ✅ Импортировано {count} пользователей")
    except Exception as e:
        print(f"   ⚠️ Ошибка импорта пользователей: {e}")
    
    # 5. Импорт пунктов выдачи
    try:
        wb = openpyxl.load_workbook('Пункты выдачи_import.xlsx')
        ws = wb.active
        count = 0
        for row in range(2, ws.max_row + 1):
            address = ws.cell(row, 1).value
            if address:
                cursor.execute("INSERT INTO pickup_points (address) VALUES (%s)", (address,))
                count += 1
        print(f"   ✅ Импортировано {count} пунктов выдачи")
    except Exception as e:
        print(f"   ⚠️ Ошибка импорта пунктов выдачи: {e}")
    
    # 6. Импорт заказов
    try:
        wb = openpyxl.load_workbook('Заказ_import.xlsx')
        ws = wb.active
        
        cursor.execute("SELECT id, full_name FROM users")
        user_map = {name: id for id, name in cursor.fetchall()}
        cursor.execute("SELECT id, name FROM order_statuses")
        status_map = {name: id for id, name in cursor.fetchall()}
        cursor.execute("SELECT id, address FROM pickup_points")
        point_map = {addr: id for id, addr in cursor.fetchall()}
        
        order_count = 0
        for row in range(2, ws.max_row + 1):
            order_num = ws.cell(row, 1).value
            article_str = ws.cell(row, 2).value  # "А112Т4, 2, G843H5, 2"
            order_date = ws.cell(row, 3).value
            delivery_date = ws.cell(row, 4).value
            address = ws.cell(row, 5).value
            client_name = ws.cell(row, 6).value
            pickup_code = str(ws.cell(row, 7).value) if ws.cell(row, 7).value else ''
            status_name = ws.cell(row, 8).value or 'Новый'
            
            # Пропускаем некорректные даты
            if not order_date or order_date == '30.02.2024':
                continue
            
            user_id = user_map.get(client_name)
            status_id = status_map.get(status_name, 1)
            pickup_point_id = point_map.get(address)
            
            if not pickup_point_id and address:
                cursor.execute("INSERT INTO pickup_points (address) VALUES (%s)", (address,))
                pickup_point_id = cursor.lastrowid
            
            cursor.execute('''
                INSERT INTO orders (user_id, order_date, delivery_date, pickup_point_id, status_id, pickup_code)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (user_id, order_date, delivery_date, pickup_point_id, status_id, pickup_code))
            
            order_id = cursor.lastrowid
            
            # Разбираем состав заказа "А112Т4, 2, G843H5, 2"
            parts = [p.strip() for p in article_str.split(',')]
            for i in range(0, len(parts), 2):
                if i + 1 < len(parts):
                    article = parts[i]
                    quantity = int(parts[i + 1])
                    cursor.execute("SELECT id FROM products WHERE article = %s", (article,))
                    product = cursor.fetchone()
                    if product:
                        cursor.execute('''
                            INSERT INTO order_details (order_id, product_id, quantity)
                            VALUES (%s, %s, %s)
                        ''', (order_id, product[0], quantity))
            
            order_count += 1
        print(f"   ✅ Импортировано {order_count} заказов")
    except Exception as e:
        print(f"   ⚠️ Ошибка импорта заказов: {e}")

if __name__ == "__main__":
    create_database()