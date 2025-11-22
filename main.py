import tkinter as tk
from tkinter import ttk, messagebox
import getpass
from Database import Database
from gui_manager import ManagerGUI
from gui_operator import OperatorGUI


class LoginGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.db = Database()
        self.current_user = None
        self.setup_login_ui()

    def setup_login_ui(self):
        self.root.title("Система управления рабочими местами - Вход")
        self.root.geometry("400x200")
        self.root.resizable(False, False)

        # Центрирование окна
        self.root.eval('tk::PlaceWindow . center')

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(main_frame, text="Вход в систему",
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Поля ввода
        ttk.Label(main_frame, text="Логин:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(main_frame, width=20)
        self.username_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(main_frame, text="Пароль:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(main_frame, width=20, show="*")
        self.password_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Войти",
                   command=self.login).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Выход",
                   command=self.root.quit).pack(side=tk.LEFT, padx=10)

        # Бинд Enter на логин
        self.root.bind('<Return>', lambda event: self.login())

        # Настройка весов
        main_frame.columnconfigure(1, weight=1)
        self.username_entry.focus()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль!")
            return

        user = self.db.get_user(username, password)
        if user:
            self.current_user = user
            self.open_workplace_gui()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль!")
            self.password_entry.delete(0, tk.END)
            self.username_entry.focus()

    def open_workplace_gui(self):
        self.root.withdraw()  # Скрыть окно логина

        workplace_window = tk.Toplevel(self.root)

        if self.current_user.role == 'manager':
            ManagerGUI(workplace_window, self.current_user, self.logout)
        else:
            OperatorGUI(workplace_window, self.current_user, self.logout)

        workplace_window.protocol("WM_DELETE_WINDOW", self.logout)

    def logout(self):
        # Закрыть все дочерние окна
        for window in self.root.winfo_children():
            if isinstance(window, tk.Toplevel):
                window.destroy()

        self.current_user = None
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.root.deiconify()  # Показать окно логина
        self.username_entry.focus()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = LoginGUI()
    app.run()