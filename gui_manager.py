import tkinter as tk
from tkinter import ttk, messagebox
from Database import Database
from models import Task
import sqlite3


class ManagerGUI:
    def __init__(self, master, user, logout_callback):
        self.master = master
        self.user = user
        self.logout_callback = logout_callback
        self.db = Database()
        self.setup_ui()
        self.refresh_tasks()

    def setup_ui(self):
        self.master.title(f"Панель руководителя - {self.user.username}")
        self.master.geometry("1000x600")

        # Основной фрейм
        main_frame = ttk.Frame(self.master, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Заголовок
        ttk.Label(main_frame, text="Система управления рабочими местами",
                  font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Левая панель - назначение задач
        left_frame = ttk.LabelFrame(main_frame, text="Назначение новой задачи", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))

        # Поля для ввода задачи
        ttk.Label(left_frame, text="Оператор:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.operator_var = tk.StringVar()
        self.operator_combo = ttk.Combobox(left_frame, textvariable=self.operator_var, state="readonly")
        self.operator_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        self.load_operators()

        ttk.Label(left_frame, text="Название задачи:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(left_frame, width=30)
        self.title_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(left_frame, text="Описание:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.desc_text = tk.Text(left_frame, width=30, height=5)
        self.desc_text.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Button(left_frame, text="Назначить задачу",
                   command=self.assign_task).grid(row=3, column=0, columnspan=2, pady=10)

        # Правая панель - список задач
        right_frame = ttk.LabelFrame(main_frame, text="Статусы задач", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Таблица задач
        columns = ('ID', 'Название', 'Оператор', 'Статус', 'Создана', 'Начата', 'Завершена')
        self.tasks_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=15)

        # Настройка колонок
        self.tasks_tree.heading('ID', text='ID')
        self.tasks_tree.heading('Название', text='Название')
        self.tasks_tree.heading('Оператор', text='Оператор')
        self.tasks_tree.heading('Статус', text='Статус')
        self.tasks_tree.heading('Создана', text='Создана')
        self.tasks_tree.heading('Начата', text='Начата')
        self.tasks_tree.heading('Завершена', text='Завершена')

        self.tasks_tree.column('ID', width=50)
        self.tasks_tree.column('Название', width=150)
        self.tasks_tree.column('Оператор', width=100)
        self.tasks_tree.column('Статус', width=100)
        self.tasks_tree.column('Создана', width=120)
        self.tasks_tree.column('Начата', width=120)
        self.tasks_tree.column('Завершена', width=120)

        self.tasks_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Scrollbar для таблицы
        scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.tasks_tree.yview)
        self.tasks_tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="Обновить",
                   command=self.refresh_tasks).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Выйти",
                   command=self.logout_callback).pack(side=tk.LEFT, padx=5)

        # Настройка весов для растягивания
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        left_frame.columnconfigure(1, weight=1)

    def load_operators(self):
        operators = self.db.get_operators()
        operator_list = [f"{op[0]} - {op[1]}" for op in operators]
        self.operator_combo['values'] = operator_list
        if operator_list:
            self.operator_combo.set(operator_list[0])

    def assign_task(self):
        operator_str = self.operator_var.get()
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()

        if not operator_str or not title:
            messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
            return

        try:
            # Извлекаем ID оператора из строки "ID - Имя"
            operator_id = int(operator_str.split(' - ')[0])

            task = Task(
                task_id=None,
                title=title,
                description=description,
                assigned_to=operator_id,
                assigned_by=self.user.user_id
            )

            task_id = self.db.create_task(task)
            messagebox.showinfo("Успех", f"Задача успешно создана! ID: {task_id}")

            # Очистка полей
            self.title_entry.delete(0, tk.END)
            self.desc_text.delete("1.0", tk.END)
            self.refresh_tasks()

        except (ValueError, IndexError) as e:
            messagebox.showerror("Ошибка", "Ошибка при создании задачи!")

    def refresh_tasks(self):
        # Очистка таблицы
        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        # Загрузка задач
        tasks = self.db.get_all_tasks()
        for task in tasks:
            self.tasks_tree.insert('', tk.END, values=(
                task[0],  # ID
                task[1],  # Название
                task[4],  # Оператор
                task[3],  # Статус
                task[6][:16] if task[6] else '',  # Создана
                task[7][:16] if task[7] else '',  # Начата
                task[8][:16] if task[8] else ''  # Завершена
            ))