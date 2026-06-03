import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from config import PROJECT_NAME, get_connection, FONT_FAMILY, COLORS, IMAGES_DIR, PLACEHOLDER_IMAGE
from PIL import Image, ImageTk
import os
import shutil

class MainWindow:
    # Счётчик открытых окон редактирования
    _edit_windows_count = 0
    
    def __init__(self, user_id, login, role, name, phone, address):
        self.user_id = user_id
        self.login = login
        self.role = role
        self.name = name
        self.phone = phone
        self.address = address
        
        # Сначала создаём корневое окно
        self.root = tk.Tk()
        self.root.title(f"{PROJECT_NAME} - {name}")
        self.root.geometry("1300x750")
        self.root.configure(bg=COLORS['primary_bg'])
        
        # Теперь можно создавать StringVar (после создания Tk)
        self.search_var = tk.StringVar()
        self.discount_filter_var = tk.StringVar(value="Все диапазоны")
        self.sort_var = tk.StringVar(value="none")
        self.current_products = []
        
        # Применяем стиль
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview', font=(FONT_FAMILY, 9))
        style.configure('Treeview.Heading', font=(FONT_FAMILY, 10, 'bold'))
        
        self.show_header()
        self.show_menu()
        
        self.content_frame = tk.Frame(self.root, bg=COLORS['primary_bg'])
        self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.show_products()
        self.root.mainloop()
    
    def show_header(self):
        """Верхняя панель с информацией о пользователе"""
        header = tk.Frame(self.root, bg=COLORS['secondary_bg'], height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        # Логотип (если есть)
        try:
            logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                logo_img = logo_img.resize((50, 50), Image.Resampling.LANCZOS)
                logo_photo = ImageTk.PhotoImage(logo_img)
                logo_label = tk.Label(header, image=logo_photo, bg=COLORS['secondary_bg'])
                logo_label.image = logo_photo
                logo_label.pack(side="left", padx=10, pady=10)
        except:
            pass
        
        # Информация о пользователе
        tk.Label(header, text=f"Добро пожаловать, {self.name}!",
                font=(FONT_FAMILY, 14, "bold"),
                bg=COLORS['secondary_bg'], fg=COLORS['accent']).pack(side="left", padx=20)
        
        role_text = {
            "admin": "👑 Администратор",
            "manager": "📋 Менеджер",
            "client": "👤 Клиент",
            "guest": "👁️ Гость"
        }.get(self.role, "Гость")
        
        tk.Label(header, text=role_text,
                font=(FONT_FAMILY, 12),
                bg=COLORS['secondary_bg']).pack(side="left", padx=10)
        
        # ФИО пользователя в правом верхнем углу
        tk.Label(header, text=f"{self.name}",
                font=(FONT_FAMILY, 11, "italic"),
                bg=COLORS['secondary_bg']).pack(side="right", padx=20)
        
        tk.Button(header, text="Выйти", command=self.logout,
                 bg="#FF4444", fg="white", font=(FONT_FAMILY, 10, "bold"),
                 cursor="hand2").pack(side="right", padx=10)
    
    def show_menu(self):
        """Навигационное меню"""
        menu_frame = tk.Frame(self.root, bg=COLORS['accent'], height=45)
        menu_frame.pack(fill="x")
        menu_frame.pack_propagate(False)
        
        btn_style = {"font": (FONT_FAMILY, 11), "bg": COLORS['accent'], "fg": "white",
                    "relief": "flat", "cursor": "hand2", "padx": 15, "pady": 5}
        
        tk.Button(menu_frame, text="📚 Товары", command=self.show_products,
                 **btn_style).pack(side="left", padx=5, pady=5)
        
        if self.role in ["manager", "admin"]:
            tk.Button(menu_frame, text="📦 Заказы", command=self.show_orders,
                     **btn_style).pack(side="left", padx=5, pady=5)
        
        if self.role == "admin":
            tk.Button(menu_frame, text="➕ Добавить товар", command=self.add_product,
                     **btn_style).pack(side="left", padx=5, pady=5)
    
    def show_products(self):
        """Отображение списка товаров с поиском, фильтрацией и сортировкой"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Заголовок
        tk.Label(self.content_frame, text="КАТАЛОГ КНИГ",
                font=(FONT_FAMILY, 20, "bold"),
                bg=COLORS['primary_bg'], fg=COLORS['accent']).pack(pady=15)
        
        # Панель поиска и фильтров (только для менеджера и админа)
        if self.role in ["manager", "admin"]:
            self.create_filter_panel()
        
        # Таблица товаров
        self.create_products_table()
        
        # Загружаем данные
        self.load_products()
    
    def create_filter_panel(self):
        """Создание панели фильтрации и поиска"""
        filter_frame = tk.LabelFrame(self.content_frame, text="🔍 Поиск и фильтры",
                                     font=(FONT_FAMILY, 11, "bold"),
                                     bg=COLORS['secondary_bg'], fg=COLORS['accent'],
                                     padx=15, pady=10)
        filter_frame.pack(fill="x", padx=20, pady=10)
        
        # Строка поиска
        row1 = tk.Frame(filter_frame, bg=COLORS['secondary_bg'])
        row1.pack(fill="x", pady=5)
        
        tk.Label(row1, text="Поиск:", font=(FONT_FAMILY, 10),
                bg=COLORS['secondary_bg']).pack(side="left", padx=5)
        
        self.search_entry = tk.Entry(row1, textvariable=self.search_var,
                                     font=(FONT_FAMILY, 10), width=40)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.load_products())
        
        # Фильтр по скидке
        row2 = tk.Frame(filter_frame, bg=COLORS['secondary_bg'])
        row2.pack(fill="x", pady=5)
        
        tk.Label(row2, text="Фильтр по скидке:", font=(FONT_FAMILY, 10),
                bg=COLORS['secondary_bg']).pack(side="left", padx=5)
        
        discount_options = ["Все диапазоны", "0-12.99%", "13-16.99%", "17% и более"]
        self.discount_combo = ttk.Combobox(row2, textvariable=self.discount_filter_var,
                                           values=discount_options, state="readonly",
                                           width=20, font=(FONT_FAMILY, 10))
        self.discount_combo.pack(side="left", padx=5)
        self.discount_combo.bind('<<ComboboxSelected>>', lambda e: self.load_products())
        
        # Сортировка
        row3 = tk.Frame(filter_frame, bg=COLORS['secondary_bg'])
        row3.pack(fill="x", pady=5)
        
        tk.Label(row3, text="Сортировка:", font=(FONT_FAMILY, 10),
                bg=COLORS['secondary_bg']).pack(side="left", padx=5)
        
        sort_options = [
            ("Без сортировки", "none"),
            ("По цене ↑", "price_asc"),
            ("По цене ↓", "price_desc"),
            ("По количеству ↑", "stock_asc"),
            ("По количеству ↓", "stock_desc")
        ]
        
        for text, value in sort_options:
            tk.Radiobutton(row3, text=text, variable=self.sort_var, value=value,
                          bg=COLORS['secondary_bg'], font=(FONT_FAMILY, 9),
                          command=self.load_products).pack(side="left", padx=10)
        
        # Кнопка сброса
        tk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters,
                 bg=COLORS['accent'], fg="white", font=(FONT_FAMILY, 10),
                 cursor="hand2").pack(pady=5)
    
    def create_products_table(self):
        """Создание таблицы для отображения товаров"""
        table_frame = tk.Frame(self.content_frame, bg=COLORS['primary_bg'])
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Скроллы
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_x = tk.Scrollbar(table_frame, orient="horizontal")
        
        columns = ("ID", "Фото", "Артикул", "Название", "Категория", "Издатель",
                   "Цена", "Скидка", "Цена со скидкой", "В наличии")
        
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                 yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set,
                                 height=20)
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        # Настройка колонок
        col_widths = {
            "ID": 50, "Фото": 100, "Артикул": 80, "Название": 250,
            "Категория": 120, "Издатель": 120, "Цена": 80, "Скидка": 70,
            "Цена со скидкой": 100, "В наличии": 80
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 100), minwidth=50)
        
        # Теги для условного форматирования
        self.tree.tag_configure('out_of_stock', background=COLORS['out_of_stock'])
        self.tree.tag_configure('high_discount', background=COLORS['discount_bg'])
        self.tree.tag_configure('normal', background='white')
        
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        
        # Обработчики
        self.tree.bind("<Double-1>", self.on_product_double_click)
    
    def load_products(self):
        """Загрузка товаров с применением фильтров и сортировки"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Базовый запрос
            query = """
                SELECT p.*, 
                       c.name as category_name,
                       m.name as manufacturer_name,
                       s.name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE 1=1
            """
            params = []
            
            # Поиск по текстовым полям
            search_text = self.search_var.get().strip()
            if search_text:
                query += """ AND (
                    p.name LIKE %s OR 
                    p.article LIKE %s OR 
                    p.description LIKE %s OR
                    c.name LIKE %s OR
                    m.name LIKE %s OR
                    s.name LIKE %s
                )"""
                like = f"%{search_text}%"
                params.extend([like, like, like, like, like, like])
            
            # Фильтр по скидке
            discount_filter = self.discount_filter_var.get()
            if discount_filter == "0-12.99%":
                query += " AND p.discount_percent BETWEEN 0 AND 12.99"
            elif discount_filter == "13-16.99%":
                query += " AND p.discount_percent BETWEEN 13 AND 16.99"
            elif discount_filter == "17% и более":
                query += " AND p.discount_percent >= 17"
            
            # Сортировка
            sort_by = self.sort_var.get()
            if sort_by == "price_asc":
                query += " ORDER BY p.price ASC"
            elif sort_by == "price_desc":
                query += " ORDER BY p.price DESC"
            elif sort_by == "stock_asc":
                query += " ORDER BY p.quantity_in_stock ASC"
            elif sort_by == "stock_desc":
                query += " ORDER BY p.quantity_in_stock DESC"
            else:
                query += " ORDER BY p.id ASC"
            
            cursor.execute(query, params)
            products = cursor.fetchall()
            conn.close()
            
            # Отображаем товары
            for product in products:
                self.insert_product_row(product)
                
        except Exception as e:
            print(f"Ошибка загрузки товаров: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить товары: {e}")
    
    def insert_product_row(self, product):
        """Вставка строки товара с условным форматированием"""
        # Вычисляем цену со скидкой
        discount = float(product['discount_percent'] or 0)
        price = float(product['price'])
        final_price = price * (100 - discount) / 100
        
        # Форматирование цены
        if discount > 0:
            price_display = f"~~{price:.2f}₽~~"
            final_price_display = f"{final_price:.2f}₽"
        else:
            price_display = f"{price:.2f}₽"
            final_price_display = ""
        
        # Загрузка фото
        photo_image = self.load_product_image(product['image_path'])
        
        # Определяем тег для строки
        if product['quantity_in_stock'] == 0:
            tag = 'out_of_stock'
        elif discount > 25:
            tag = 'high_discount'
        else:
            tag = 'normal'
        
        values = (
            product['id'],
            photo_image,
            product['article'] or '',
            (product['name'] or '')[:50],
            product['category_name'] or '',
            product['manufacturer_name'] or '',
            price_display,
            f"{discount}%" if discount > 0 else "-",
            final_price_display,
            product['quantity_in_stock']
        )
        
        self.tree.insert("", "end", values=values, tags=(tag,), 
                        iid=str(product['id']))
    
    def load_product_image(self, image_path):
        """Загрузка изображения товара или заглушки"""
        if image_path and os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                img = img.resize((80, 60), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            except:
                pass
        
        # Заглушка
        if os.path.exists(PLACEHOLDER_IMAGE):
            try:
                img = Image.open(PLACEHOLDER_IMAGE)
                img = img.resize((80, 60), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            except:
                pass
        return None
    
    def reset_filters(self):
        """Сброс всех фильтров"""
        self.search_var.set("")
        self.discount_filter_var.set("Все диапазоны")
        self.sort_var.set("none")
        self.load_products()
    
    def on_product_double_click(self, event):
        """Обработка двойного клика по товару (только для админа - редактирование)"""
        if self.role == "admin":
            selected = self.tree.selection()
            if selected:
                product_id = int(selected[0])
                self.edit_product(product_id)
        elif self.role in ["manager", "client", "guest"]:
            # Просмотр информации о товаре
            selected = self.tree.selection()
            if selected:
                product_id = int(selected[0])
                self.show_product_details(product_id)
    
    def show_product_details(self, product_id):
        """Показ детальной информации о товаре"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT p.*, c.name as category_name, m.name as manufacturer_name, s.name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.id = %s
            """, (product_id,))
            product = cursor.fetchone()
            conn.close()
            
            if not product:
                return
            
            # Создаём окно деталей
            detail_window = tk.Toplevel(self.root)
            detail_window.title(f"Информация о товаре - {product['name']}")
            detail_window.geometry("600x500")
            detail_window.configure(bg=COLORS['primary_bg'])
            detail_window.grab_set()
            
            # Заголовок
            tk.Label(detail_window, text=product['name'],
                    font=(FONT_FAMILY, 16, "bold"), bg=COLORS['primary_bg'],
                    fg=COLORS['accent']).pack(pady=15)
            
            # Фото
            if product['image_path'] and os.path.exists(product['image_path']):
                try:
                    img = Image.open(product['image_path'])
                    img = img.resize((200, 150), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    tk.Label(detail_window, image=photo, bg=COLORS['primary_bg']).pack(pady=10)
                    detail_window.photo = photo
                except:
                    pass
            
            # Информация
            info_frame = tk.Frame(detail_window, bg=COLORS['secondary_bg'], padx=20, pady=15)
            info_frame.pack(fill="both", expand=True, padx=30, pady=10)
            
            info = [
                ("Артикул:", product['article']),
                ("Категория:", product['category_name']),
                ("Издатель:", product['manufacturer_name']),
                ("Поставщик:", product['supplier_name']),
                ("Цена:", f"{product['price']} ₽"),
                ("Скидка:", f"{product['discount_percent']}%"),
                ("Цена со скидкой:", f"{product['price'] * (100 - (product['discount_percent'] or 0)) / 100:.2f} ₽"),
                ("В наличии:", product['quantity_in_stock']),
                ("Единица измерения:", product['unit']),
            ]
            
            row = 0
            for label, value in info:
                tk.Label(info_frame, text=label, font=(FONT_FAMILY, 11, "bold"),
                        bg=COLORS['secondary_bg']).grid(row=row, column=0, sticky="e", padx=10, pady=5)
                tk.Label(info_frame, text=str(value or "-"), font=(FONT_FAMILY, 11),
                        bg=COLORS['secondary_bg']).grid(row=row, column=1, sticky="w", padx=10, pady=5)
                row += 1
            
            # Описание
            if product['description']:
                tk.Label(info_frame, text="Описание:", font=(FONT_FAMILY, 11, "bold"),
                        bg=COLORS['secondary_bg']).grid(row=row, column=0, sticky="ne", padx=10, pady=5)
                desc_text = tk.Text(info_frame, height=5, width=40, font=(FONT_FAMILY, 10),
                                    wrap="word", relief="flat", bg="white")
                desc_text.grid(row=row, column=1, padx=10, pady=5)
                desc_text.insert("1.0", product['description'])
                desc_text.config(state="disabled")
            
            tk.Button(detail_window, text="Закрыть", command=detail_window.destroy,
                     bg=COLORS['accent'], fg="white", font=(FONT_FAMILY, 11),
                     padx=20, pady=5).pack(pady=15)
                    
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить детали: {e}")
    
    def add_product(self):
        """Добавление нового товара (только для админа)"""
        if self.role != "admin":
            messagebox.showerror("Доступ запрещён", "Только администратор может добавлять товары!")
            return
        
        ProductEditWindow(self.root, self, is_new=True)
    
    def edit_product(self, product_id):
        """Редактирование товара (только для админа)"""
        if self.role != "admin":
            return
        
        ProductEditWindow(self.root, self, is_new=False, product_id=product_id)
    
    def show_orders(self):
        """Отображение списка заказов (для менеджера и админа)"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(self.content_frame, text="УПРАВЛЕНИЕ ЗАКАЗАМИ",
                font=(FONT_FAMILY, 20, "bold"),
                bg=COLORS['primary_bg'], fg=COLORS['accent']).pack(pady=15)
        
        # Панель для админа
        if self.role == "admin":
            btn_frame = tk.Frame(self.content_frame, bg=COLORS['primary_bg'])
            btn_frame.pack(pady=10)
            tk.Button(btn_frame, text="➕ Добавить заказ", command=self.add_order,
                     bg=COLORS['accent'], fg="white", font=(FONT_FAMILY, 11),
                     cursor="hand2", padx=15).pack(side="left", padx=5)
        
        # Таблица заказов
        table_frame = tk.Frame(self.content_frame, bg=COLORS['primary_bg'])
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        
        columns = ("ID", "Клиент", "Дата заказа", "Дата выдачи", "Адрес выдачи", "Статус", "Код получения")
        
        self.orders_tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                        yscrollcommand=scroll_y.set, height=20)
        scroll_y.config(command=self.orders_tree.yview)
        
        col_widths = {"ID": 50, "Клиент": 180, "Дата заказа": 100, "Дата выдачи": 100,
                     "Адрес выдачи": 250, "Статус": 100, "Код получения": 100}
        
        for col in columns:
            self.orders_tree.heading(col, text=col)
            self.orders_tree.column(col, width=col_widths.get(col, 100))
        
        self.orders_tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        
        # Загрузка заказов
        self.load_orders()
        
        # Обработчики
        if self.role == "admin":
            self.orders_tree.bind("<Double-1>", self.on_order_double_click)
    
    def load_orders(self):
        """Загрузка заказов из БД"""
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)
        
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT o.*, u.full_name as client_name, os.name as status_name, pp.address as pickup_address
                FROM orders o
                JOIN users u ON o.user_id = u.id
                JOIN order_statuses os ON o.status_id = os.id
                LEFT JOIN pickup_points pp ON o.pickup_point_id = pp.id
                ORDER BY o.order_date DESC
            """)
            
            for order in cursor.fetchall():
                self.orders_tree.insert("", "end", iid=str(order['id']), values=(
                    order['id'],
                    order['client_name'],
                    order['order_date'],
                    order['delivery_date'] or "-",
                    order['pickup_address'] or "-",
                    order['status_name'],
                    order['pickup_code'] or "-"
                ))
            
            conn.close()
        except Exception as e:
            print(f"Ошибка загрузки заказов: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить заказы: {e}")
    
    def on_order_double_click(self, event):
        """Обработка двойного клика по заказу (редактирование для админа)"""
        if self.role == "admin":
            selected = self.orders_tree.selection()
            if selected:
                order_id = int(selected[0])
                self.edit_order(order_id)
    
    def add_order(self):
        """Добавление нового заказа (админ)"""
        OrderEditWindow(self.root, self, is_new=True)
    
    def edit_order(self, order_id):
        """Редактирование заказа (админ)"""
        OrderEditWindow(self.root, self, is_new=False, order_id=order_id)
    
    def delete_product(self, product_id):
        """Удаление товара с проверкой наличия в заказах"""
        if self.role != "admin":
            messagebox.showerror("Доступ запрещён", "Только администратор может удалять товары!")
            return
        
        # Проверяем, есть ли товар в заказах
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM order_details WHERE product_id = %s", (product_id,))
            count = cursor.fetchone()[0]
            conn.close()
            
            if count > 0:
                messagebox.showerror("Ошибка", 
                                    f"Невозможно удалить товар, так как он присутствует в {count} заказах!\n"
                                    "Сначала удалите или измените заказы с этим товаром.")
                return
            
            if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот товар?"):
                conn = get_connection()
                cursor = conn.cursor()
                
                # Получаем путь к изображению
                cursor.execute("SELECT image_path FROM products WHERE id = %s", (product_id,))
                result = cursor.fetchone()
                if result and result[0] and os.path.exists(result[0]):
                    try:
                        os.remove(result[0])
                    except:
                        pass
                
                cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Успех", "Товар удалён!")
                self.load_products()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить: {e}")
    
    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.root.destroy()
            from login import LoginWindow
            LoginWindow()


class ProductEditWindow:
    """Окно добавления/редактирования товара (только админ)"""
    
    def __init__(self, parent, main_window, is_new=True, product_id=None):
        # Проверка на уже открытое окно
        if MainWindow._edit_windows_count >= 1:
            messagebox.showwarning("Внимание", "Окно редактирования товара уже открыто!")
            return
        
        MainWindow._edit_windows_count += 1
        self.main_window = main_window
        self.product_id = product_id
        self.is_new = is_new
        self.image_path = None
        self.new_image_file = None
        
        self.window = tk.Toplevel(parent)
        title = "Добавление товара" if is_new else f"Редактирование товара ID: {product_id}"
        self.window.title(title)
        self.window.geometry("550x700")
        self.window.configure(bg=COLORS['primary_bg'])
        self.window.grab_set()
        
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.create_widgets()
        
        if not is_new and product_id:
            self.load_product_data()
    
    def create_widgets(self):
        """Создание полей формы"""
        # Заголовок
        tk.Label(self.window, text="ДАННЫЕ ТОВАРА",
                font=(FONT_FAMILY, 16, "bold"),
                bg=COLORS['primary_bg'], fg=COLORS['accent']).pack(pady=15)
        
        main_frame = tk.Frame(self.window, bg=COLORS['secondary_bg'], padx=20, pady=20)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Поля формы
        fields = [
            ("Артикул:", "article", tk.Entry),
            ("Наименование:", "name", tk.Entry),
            ("Категория:", "category", ttk.Combobox),
            ("Издатель:", "manufacturer", ttk.Combobox),
            ("Поставщик:", "supplier", ttk.Combobox),
            ("Цена:", "price", tk.Entry),
            ("Единица измерения:", "unit", tk.Entry),
            ("Количество на складе:", "quantity", tk.Entry),
            ("Скидка (%):", "discount", tk.Entry),
        ]
        
        self.widgets = {}
        row = 0
        
        for label, key, widget_type in fields:
            tk.Label(main_frame, text=label, font=(FONT_FAMILY, 11),
                    bg=COLORS['secondary_bg']).grid(row=row, column=0, sticky="e", padx=10, pady=8)
            
            if widget_type == ttk.Combobox:
                widget = widget_type(main_frame, width=30, font=(FONT_FAMILY, 10))
                if key == "category":
                    self.load_categories(widget)
                elif key == "manufacturer":
                    self.load_manufacturers(widget)
                elif key == "supplier":
                    self.load_suppliers(widget)
            else:
                widget = widget_type(main_frame, width=33, font=(FONT_FAMILY, 10))
            
            widget.grid(row=row, column=1, padx=10, pady=8)
            self.widgets[key] = widget
            row += 1
        
        # Описание
        tk.Label(main_frame, text="Описание:", font=(FONT_FAMILY, 11),
                bg=COLORS['secondary_bg']).grid(row=row, column=0, sticky="ne", padx=10, pady=8)
        self.description_text = tk.Text(main_frame, height=5, width=33, font=(FONT_FAMILY, 10))
        self.description_text.grid(row=row, column=1, padx=10, pady=8)
        row += 1
        
        # Фото
        tk.Label(main_frame, text="Фото:", font=(FONT_FAMILY, 11),
                bg=COLORS['secondary_bg']).grid(row=row, column=0, sticky="e", padx=10, pady=8)
        
        photo_frame = tk.Frame(main_frame, bg=COLORS['secondary_bg'])
        photo_frame.grid(row=row, column=1, sticky="w", padx=10, pady=8)
        
        self.photo_label = tk.Label(photo_frame, text="Файл не выбран",
                                    bg=COLORS['secondary_bg'], fg="gray",
                                    font=(FONT_FAMILY, 9))
        self.photo_label.pack(side="left", padx=5)
        
        tk.Button(photo_frame, text="Выбрать фото", command=self.choose_image,
                 bg=COLORS['accent'], fg="white", font=(FONT_FAMILY, 9),
                 cursor="hand2").pack(side="left", padx=5)
        row += 1
        
        # Кнопки
        btn_frame = tk.Frame(main_frame, bg=COLORS['secondary_bg'])
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        tk.Button(btn_frame, text="Сохранить", command=self.save_product,
                 bg="green", fg="white", font=(FONT_FAMILY, 12, "bold"),
                 padx=20, cursor="hand2").pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="Отмена", command=self.on_close,
                 bg="gray", fg="white", font=(FONT_FAMILY, 12),
                 padx=20, cursor="hand2").pack(side="left", padx=10)
    
    def load_categories(self, combobox):
        """Загрузка категорий в выпадающий список"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM categories ORDER BY name")
            categories = [row[0] for row in cursor.fetchall()]
            conn.close()
            combobox['values'] = categories
        except Exception as e:
            print(f"Ошибка загрузки категорий: {e}")
    
    def load_manufacturers(self, combobox):
        """Загрузка издателей"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM manufacturers ORDER BY name")
            manufacturers = [row[0] for row in cursor.fetchall()]
            conn.close()
            combobox['values'] = manufacturers
        except Exception as e:
            print(f"Ошибка загрузки производителей: {e}")
    
    def load_suppliers(self, combobox):
        """Загрузка поставщиков"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM suppliers ORDER BY name")
            suppliers = [row[0] for row in cursor.fetchall()]
            conn.close()
            combobox['values'] = suppliers
        except Exception as e:
            print(f"Ошибка загрузки поставщиков: {e}")
    
    def load_product_data(self):
        """Загрузка данных товара для редактирования"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM products WHERE id = %s", (self.product_id,))
            product = cursor.fetchone()
            conn.close()
            
            if product:
                self.widgets['article'].insert(0, product['article'] or '')
                self.widgets['name'].insert(0, product['name'] or '')
                self.widgets['price'].insert(0, str(product['price']))
                self.widgets['unit'].insert(0, product['unit'] or 'шт.')
                self.widgets['quantity'].insert(0, str(product['quantity_in_stock']))
                self.widgets['discount'].insert(0, str(product['discount_percent'] or 0))
                self.description_text.insert("1.0", product['description'] or '')
                self.image_path = product['image_path']
                
                if self.image_path and os.path.exists(self.image_path):
                    self.photo_label.config(text=os.path.basename(self.image_path), fg="green")
                
                # Загрузка значений в комбобоксы
                conn2 = get_connection()
                cursor2 = conn2.cursor()
                
                if product['category_id']:
                    cursor2.execute("SELECT name FROM categories WHERE id = %s", (product['category_id'],))
                    cat = cursor2.fetchone()
                    if cat:
                        self.widgets['category'].set(cat[0])
                
                if product['manufacturer_id']:
                    cursor2.execute("SELECT name FROM manufacturers WHERE id = %s", (product['manufacturer_id'],))
                    manuf = cursor2.fetchone()
                    if manuf:
                        self.widgets['manufacturer'].set(manuf[0])
                
                if product['supplier_id']:
                    cursor2.execute("SELECT name FROM suppliers WHERE id = %s", (product['supplier_id'],))
                    supp = cursor2.fetchone()
                    if supp:
                        self.widgets['supplier'].set(supp[0])
                
                conn2.close()
        except Exception as e:
            print(f"Ошибка загрузки данных товара: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
    
    def choose_image(self):
        """Выбор изображения для товара"""
        filetypes = [("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        filename = filedialog.askopenfilename(title="Выберите изображение", filetypes=filetypes)
        
        if filename:
            try:
                # Проверяем и изменяем размер
                img = Image.open(filename)
                img = img.resize((300, 200), Image.Resampling.LANCZOS)
                
                # Сохраняем во временный файл
                os.makedirs(IMAGES_DIR, exist_ok=True)
                temp_filename = os.path.join(IMAGES_DIR, f"temp_{os.path.basename(filename)}")
                img.save(temp_filename)
                self.new_image_file = temp_filename
                self.photo_label.config(text=os.path.basename(filename), fg="green")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {e}")
    
    def save_product(self):
        """Сохранение товара в БД"""
        try:
            # Проверка обязательных полей
            name = self.widgets['name'].get().strip()
            if not name:
                messagebox.showwarning("Внимание", "Введите наименование товара!")
                return
            
            price = float(self.widgets['price'].get())
            if price < 0:
                messagebox.showwarning("Внимание", "Цена не может быть отрицательной!")
                return
            
            quantity = int(self.widgets['quantity'].get() or 0)
            if quantity < 0:
                messagebox.showwarning("Внимание", "Количество не может быть отрицательным!")
                return
            
            discount = float(self.widgets['discount'].get() or 0)
            if discount < 0 or discount > 100:
                messagebox.showwarning("Внимание", "Скидка должна быть от 0 до 100%!")
                return
            
            conn = get_connection()
            cursor = conn.cursor()
            
            # Получаем ID выбранных значений
            category_name = self.widgets['category'].get()
            manufacturer_name = self.widgets['manufacturer'].get()
            supplier_name = self.widgets['supplier'].get()
            
            category_id = self.get_id_by_name(cursor, "categories", category_name)
            manufacturer_id = self.get_id_by_name(cursor, "manufacturers", manufacturer_name)
            supplier_id = self.get_id_by_name(cursor, "suppliers", supplier_name)
            
            # Обработка изображения
            final_image_path = self.image_path
            if self.new_image_file:
                # Удаляем старое фото, если есть
                if final_image_path and os.path.exists(final_image_path):
                    try:
                        os.remove(final_image_path)
                    except:
                        pass
                
                # Сохраняем новое
                os.makedirs(IMAGES_DIR, exist_ok=True)
                new_filename = f"product_{self.product_id or 'new'}_{int(os.path.getmtime(self.new_image_file))}.jpg"
                final_image_path = os.path.join(IMAGES_DIR, new_filename)
                shutil.copy(self.new_image_file, final_image_path)
                
                # Удаляем временный файл
                try:
                    os.remove(self.new_image_file)
                except:
                    pass
            
            if self.is_new:
                # Вставка нового товара
                cursor.execute("""
                    INSERT INTO products (article, name, description, category_id, manufacturer_id,
                                         supplier_id, price, unit, quantity_in_stock, discount_percent, image_path)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    self.widgets['article'].get() or None,
                    name,
                    self.description_text.get("1.0", "end-1c"),
                    category_id, manufacturer_id, supplier_id,
                    price, self.widgets['unit'].get() or 'шт.',
                    quantity, discount, final_image_path
                ))
            else:
                # Обновление существующего
                cursor.execute("""
                    UPDATE products SET
                        article=%s, name=%s, description=%s, category_id=%s,
                        manufacturer_id=%s, supplier_id=%s, price=%s, unit=%s,
                        quantity_in_stock=%s, discount_percent=%s, image_path=%s
                    WHERE id=%s
                """, (
                    self.widgets['article'].get() or None,
                    name,
                    self.description_text.get("1.0", "end-1c"),
                    category_id, manufacturer_id, supplier_id,
                    price, self.widgets['unit'].get() or 'шт.',
                    quantity, discount, final_image_path,
                    self.product_id
                ))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Успех", "Товар сохранён!")
            self.main_window.load_products()
            self.on_close()
            
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Неверный формат данных: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")
    
    def get_id_by_name(self, cursor, table, name):
        """Получение ID по имени из справочника"""
        if not name:
            return None
        cursor.execute(f"SELECT id FROM {table} WHERE name = %s", (name,))
        result = cursor.fetchone()
        if result:
            return result[0]
        return None
    
    def on_close(self):
        """Закрытие окна"""
        MainWindow._edit_windows_count -= 1
        self.window.destroy()


class OrderEditWindow:
    """Окно добавления/редактирования заказа (только админ)"""
    
    def __init__(self, parent, main_window, is_new=True, order_id=None):
        self.main_window = main_window
        self.order_id = order_id
        self.is_new = is_new
        
        self.window = tk.Toplevel(parent)
        title = "Добавление заказа" if is_new else f"Редактирование заказа №{order_id}"
        self.window.title(title)
        self.window.geometry("500x450")
        self.window.configure(bg=COLORS['primary_bg'])
        self.window.grab_set()
        
        self.create_widgets()
        
        if not is_new and order_id:
            self.load_order_data()
    
    def create_widgets(self):
        """Создание полей формы заказа"""
        tk.Label(self.window, text="ДАННЫЕ ЗАКАЗА",
                font=(FONT_FAMILY, 16, "bold"),
                bg=COLORS['primary_bg'], fg=COLORS['accent']).pack(pady=15)
        
        main_frame = tk.Frame(self.window, bg=COLORS['secondary_bg'], padx=20, pady=20)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Поля
        fields = [
            ("Клиент:", "client", ttk.Combobox),
            ("Статус заказа:", "status", ttk.Combobox),
            ("Дата заказа (ГГГГ-ММ-ДД):", "order_date", tk.Entry),
            ("Дата выдачи (ГГГГ-ММ-ДД):", "delivery_date", tk.Entry),
            ("Адрес пункта выдачи:", "address", ttk.Combobox),
            ("Код получения:", "pickup_code", tk.Entry),
        ]
        
        self.widgets = {}
        row = 0
        
        for label, key, widget_type in fields:
            tk.Label(main_frame, text=label, font=(FONT_FAMILY, 11),
                    bg=COLORS['secondary_bg']).grid(row=row, column=0, sticky="e", padx=10, pady=8)
            
            if widget_type == ttk.Combobox:
                widget = widget_type(main_frame, width=30, font=(FONT_FAMILY, 10))
                if key == "client":
                    self.load_clients(widget)
                elif key == "status":
                    self.load_statuses(widget)
                elif key == "address":
                    self.load_addresses(widget)
            else:
                widget = widget_type(main_frame, width=33, font=(FONT_FAMILY, 10))
            
            widget.grid(row=row, column=1, padx=10, pady=8)
            self.widgets[key] = widget
            row += 1
        
        # Кнопки
        btn_frame = tk.Frame(main_frame, bg=COLORS['secondary_bg'])
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        tk.Button(btn_frame, text="Сохранить", command=self.save_order,
                 bg="green", fg="white", font=(FONT_FAMILY, 12, "bold"),
                 padx=20, cursor="hand2").pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy,
                 bg="gray", fg="white", font=(FONT_FAMILY, 12),
                 padx=20, cursor="hand2").pack(side="left", padx=10)
    
    def load_clients(self, combobox):
        """Загрузка клиентов"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT full_name FROM users WHERE role_id = (SELECT id FROM roles WHERE name='client')")
            clients = [row[0] for row in cursor.fetchall()]
            conn.close()
            combobox['values'] = clients
        except Exception as e:
            print(f"Ошибка загрузки клиентов: {e}")
    
    def load_statuses(self, combobox):
        """Загрузка статусов"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM order_statuses")
            statuses = [row[0] for row in cursor.fetchall()]
            conn.close()
            combobox['values'] = statuses
        except Exception as e:
            print(f"Ошибка загрузки статусов: {e}")
    
    def load_addresses(self, combobox):
        """Загрузка адресов пунктов выдачи"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT address FROM pickup_points")
            addresses = [row[0] for row in cursor.fetchall()]
            conn.close()
            combobox['values'] = addresses
        except Exception as e:
            print(f"Ошибка загрузки адресов: {e}")
    
    def load_order_data(self):
        """Загрузка данных заказа"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT o.*, u.full_name as client_name, os.name as status_name, pp.address as pickup_address
                FROM orders o
                JOIN users u ON o.user_id = u.id
                JOIN order_statuses os ON o.status_id = os.id
                LEFT JOIN pickup_points pp ON o.pickup_point_id = pp.id
                WHERE o.id = %s
            """, (self.order_id,))
            order = cursor.fetchone()
            conn.close()
            
            if order:
                self.widgets['client'].set(order['client_name'])
                self.widgets['status'].set(order['status_name'])
                self.widgets['order_date'].insert(0, str(order['order_date']))
                if order['delivery_date']:
                    self.widgets['delivery_date'].insert(0, str(order['delivery_date']))
                self.widgets['address'].set(order['pickup_address'] or '')
                self.widgets['pickup_code'].insert(0, order['pickup_code'] or '')
        except Exception as e:
            print(f"Ошибка загрузки данных заказа: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
    
    def save_order(self):
        """Сохранение заказа"""
        try:
            client_name = self.widgets['client'].get()
            status_name = self.widgets['status'].get()
            order_date = self.widgets['order_date'].get()
            delivery_date = self.widgets['delivery_date'].get() or None
            address = self.widgets['address'].get()
            pickup_code = self.widgets['pickup_code'].get()
            
            if not client_name or not status_name or not order_date:
                messagebox.showwarning("Внимание", "Заполните обязательные поля (Клиент, Статус, Дата заказа)!")
                return
            
            conn = get_connection()
            cursor = conn.cursor()
            
            # Получаем ID
            cursor.execute("SELECT id FROM users WHERE full_name = %s AND role_id = (SELECT id FROM roles WHERE name='client')", (client_name,))
            result = cursor.fetchone()
            if not result:
                messagebox.showerror("Ошибка", "Клиент не найден!")
                conn.close()
                return
            user_id = result[0]
            
            cursor.execute("SELECT id FROM order_statuses WHERE name = %s", (status_name,))
            result = cursor.fetchone()
            if not result:
                messagebox.showerror("Ошибка", "Статус не найден!")
                conn.close()
                return
            status_id = result[0]
            
            pickup_point_id = None
            if address:
                cursor.execute("SELECT id FROM pickup_points WHERE address = %s", (address,))
                result = cursor.fetchone()
                if result:
                    pickup_point_id = result[0]
                else:
                    cursor.execute("INSERT INTO pickup_points (address) VALUES (%s)", (address,))
                    pickup_point_id = cursor.lastrowid
            
            if self.is_new:
                cursor.execute("""
                    INSERT INTO orders (user_id, order_date, delivery_date, pickup_point_id, status_id, pickup_code)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (user_id, order_date, delivery_date, pickup_point_id, status_id, pickup_code))
            else:
                cursor.execute("""
                    UPDATE orders SET
                        user_id=%s, order_date=%s, delivery_date=%s,
                        pickup_point_id=%s, status_id=%s, pickup_code=%s
                    WHERE id=%s
                """, (user_id, order_date, delivery_date, pickup_point_id, status_id, pickup_code, self.order_id))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Успех", "Заказ сохранён!")
            self.main_window.show_orders()
            self.window.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")


if __name__ == "__main__":
    # Запуск без авторизации (для теста)
    MainWindow(1, "test", "admin", "Тестовый пользователь", "", "")