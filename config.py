import os

PROJECT_NAME = "ЧитайГород - Книжный магазин"

# Конфигурация БД
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '05052006asdf',
    'database': 'book_shop'
}

# Пути к ресурсам
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
PLACEHOLDER_IMAGE = os.path.join(BASE_DIR, "picture.png")

# Стили по ТЗ
FONT_FAMILY = "Comic Sans MS"
COLORS = {
    'primary_bg': '#FFFFFF',      # основной фон
    'secondary_bg': '#ABCFCE',    # дополнительный фон  
    'accent': '#546F94',          # акцентирование внимания
    'discount_bg': '#23E1EF',     # скидка >25%
    'out_of_stock': '#CCCCCC',    # нет на складе
    'discount_price': 'red',      # перечёркнутая цена
    'final_price': 'black'        # итоговая цена
}

# Создаём папку для изображений
os.makedirs(IMAGES_DIR, exist_ok=True)

def get_connection():
    import mysql.connector
    return mysql.connector.connect(**DB_CONFIG)