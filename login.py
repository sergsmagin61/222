import tkinter as tk
from tkinter import messagebox, ttk
from config import PROJECT_NAME, get_connection, FONT_FAMILY, COLORS
from main_window import MainWindow
class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"{PROJECT_NAME} - Вход")
        self.root.geometry("500x450")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS['primary_bg'])
        
        # Применяем стиль ttk
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background=COLORS['primary_bg'], font=(FONT_FAMILY, 10))
        style.configure('TButton', font=(FONT_FAMILY, 10))
        
        # Заголовок
        tk.Label(self.root, text=PROJECT_NAME, 
                font=(FONT_FAMILY, 24, "bold"),
                bg=COLORS['primary_bg'], fg=COLORS['accent']).pack(pady=30)
        
        # Форма входа
        frame = tk.Frame(self.root, bg=COLORS['secondary_bg'], padx=30, pady=30)
        frame.pack(pady=20, padx=40, fill="both")
        
        tk.Label(frame, text="Логин:", font=(FONT_FAMILY, 12),
                bg=COLORS['secondary_bg']).grid(row=0, column=0, padx=5, pady=10, sticky="e")
        self.entry_login = tk.Entry(frame, width=25, font=(FONT_FAMILY, 12))
        self.entry_login.grid(row=0, column=1, padx=5, pady=10)
        
        tk.Label(frame, text="Пароль:", font=(FONT_FAMILY, 12),
                bg=COLORS['secondary_bg']).grid(row=1, column=0, padx=5, pady=10, sticky="e")
        self.entry_password = tk.Entry(frame, show="*", width=25, font=(FONT_FAMILY, 12))
        self.entry_password.grid(row=1, column=1, padx=5, pady=10)
        
        # Кнопки
        btn_frame = tk.Frame(frame, bg=COLORS['secondary_bg'])
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        tk.Button(btn_frame, text="Войти", command=self.check_login,
                 bg=COLORS['accent'], fg="white", font=(FONT_FAMILY, 12, "bold"),
                 width=15, padx=10).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Войти как гость", command=self.guest_login,
                 bg="#888888", fg="white", font=(FONT_FAMILY, 12),
                 width=15, padx=10).pack(side="left", padx=5)
        
        tk.Button(frame, text="Регистрация", command=self.show_register,
                 bg="orange", font=(FONT_FAMILY, 12), width=20).grid(row=3, column=0, columnspan=2, pady=10)
        
        self.root.bind('<Return>', lambda e: self.check_login())
        self.root.mainloop()
    
    def check_login(self):
        login = self.entry_login.get()
        password = self.entry_password.get()
        
        if not login or not password:
            messagebox.showwarning("Внимание", "Введите логин и пароль!")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.id, u.login, r.name, u.full_name, u.phone, u.address
            FROM users u
            JOIN roles r ON u.role_id = r.id
            WHERE u.login = %s AND u.password = %s
        ''', (login, password))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            messagebox.showinfo("Успех", f"Добро пожаловать, {user[3]}!")
            self.root.destroy()
            from main_window import MainWindow
            MainWindow(user[0], user[1], user[2], user[3], user[4], user[5])
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль!")
    
    def guest_login(self):
        self.root.destroy()
        from main_window import MainWindow
        MainWindow(None, "guest", "guest", "Гость", "", "")
    
    def show_register(self):
        reg_window = tk.Toplevel(self.root)
        reg_window.title("Регистрация")
        reg_window.geometry("450x500")
        reg_window.resizable(False, False)
        reg_window.configure(bg=COLORS['primary_bg'])
        
        tk.Label(reg_window, text="РЕГИСТРАЦИЯ", font=(FONT_FAMILY, 18, "bold"),
                bg=COLORS['primary_bg'], fg=COLORS['accent']).pack(pady=15)
        
        frame = tk.Frame(reg_window, bg=COLORS['secondary_bg'], padx=30, pady=20)
        frame.pack(pady=10, padx=30, fill="both")
        
        labels = ["Логин:*", "Пароль:*", "ФИО:*", "Телефон:", "Адрес:"]
        entries = []
        
        for i, label in enumerate(labels):
            tk.Label(frame, text=label, font=(FONT_FAMILY, 10),
                    bg=COLORS['secondary_bg']).grid(row=i, column=0, padx=5, pady=8, sticky="e")
            entry = tk.Entry(frame, width=25, font=(FONT_FAMILY, 10))
            entry.grid(row=i, column=1, padx=5, pady=8)
            entries.append(entry)
        
        tk.Label(reg_window, text="* - обязательные поля", font=(FONT_FAMILY, 8), 
                fg="gray", bg=COLORS['primary_bg']).pack()
        
        def save_registration():
            login = entries[0].get()
            password = entries[1].get()
            full_name = entries[2].get()
            phone = entries[3].get()
            address = entries[4].get()
            
            if not login or not password or not full_name:
                messagebox.showwarning("Внимание", "Заполните обязательные поля!")
                return
            
            if len(password) < 3:
                messagebox.showwarning("Внимание", "Пароль должен быть не менее 3 символов!")
                return
            
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id FROM users WHERE login = %s", (login,))
            if cursor.fetchone():
                messagebox.showerror("Ошибка", "Этот логин уже занят!")
                conn.close()
                return
            
            cursor.execute("SELECT id FROM roles WHERE name = 'client'")
            role_id = cursor.fetchone()[0]
            
            cursor.execute('''
                INSERT INTO users (login, password, role_id, full_name, phone, address)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (login, password, role_id, full_name, phone, address))
            
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Регистрация прошла успешно!")
            reg_window.destroy()
        
        tk.Button(reg_window, text="Зарегистрироваться", command=save_registration,
                 bg=COLORS['accent'], fg="white", font=(FONT_FAMILY, 12, "bold"),
                 width=20).pack(pady=20)

if __name__ == "__main__":
    LoginWindow()