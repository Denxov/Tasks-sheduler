import tkinter as tk
from tkinter import ttk, messagebox
from Database import Database


class OperatorGUI:
    def __init__(self, master, user, logout_callback):
        self.master = master
        self.user = user
        self.logout_callback = logout_callback
        self.db = Database()
        self.setup_ui()
        self.refresh_tasks()

    def setup_ui(self):
        self.master.title(f"Рабочее место оператора - {self.user.username}")
        self.master.geometry("800x500")

        # Основной фрейм
        main_frame = ttk.Frame(self.master, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Заголовок
        ttk.Label(main_frame, text="Мои задачи",
                  font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Таблица задач
        columns = ('ID', 'Название', 'Описание', 'Статус', 'Назначил')
        self.tasks_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=12)

        # Настройка колонок
        self.tasks_tree.heading('ID', text='ID')
        self.tasks_tree.heading('Название', text='Название')
        self.tasks_tree.heading('Описание', text='Описание')
        self.tasks_tree.heading('Статус', text='Статус')
        self.tasks_tree.heading('Назначил', text='Назначил')

        self.tasks_tree.column('ID', width=50)
        self.tasks_tree.column('Название', width=150)
        self.tasks_tree.column('Описание', width=250)
        self.tasks_tree.column('Статус', width=100)
        self.tasks_tree.column('Назначил', width=100)

        self.tasks_tree.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # Scrollbar для таблицы
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tasks_tree.yview)
        self.tasks_tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=1, column=3, sticky=(tk.N, tk.S))

        # Кнопки действий
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=2, column=0, columnspan=3, pady=10)

        ttk.Button(action_frame, text="Начать выполнение",
                   command=self.start_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Завершить задачу",
                   command=self.complete_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Обновить",
                   command=self.refresh_tasks).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Выйти",
                   command=self.logout_callback).pack(side=tk.LEFT, padx=5)

        # Настройка весов для растягивания
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

    def refresh_tasks(self):
        # Очистка таблицы
        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        # Загрузка задач оператора
        tasks = self.db.get_operator_tasks(self.user.user_id)
        for task in tasks:
            # Обрезаем длинное описание для таблицы
            description = task[2]
            if len(description) > 50:
                description = description[:47] + "..."

            self.tasks_tree.insert('', tk.END, values=(
                task[0],  # ID
                task[1],  # Название
                description,  # Описание
                task[3],  # Статус
                task[4]  # Назначил
            ))

    def get_selected_task_id(self):
        selection = self.tasks_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите задачу из списка!")
            return None

        item = self.tasks_tree.item(selection[0])
        return item['values'][0]  # ID задачи

    def start_task(self):
        task_id = self.get_selected_task_id()
        if task_id is None:
            return

        try:
            self.db.start_task(task_id)
            messagebox.showinfo("Успех", "Задача переведена в статус 'в работе'")
            self.refresh_tasks()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось начать задачу: {str(e)}")

    def complete_task(self):
        task_id = self.get_selected_task_id()
        if task_id is None:
            return

        try:
            self.db.complete_task(task_id)
            messagebox.showinfo("Успех", "Задача завершена!")
            self.refresh_tasks()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось завершить задачу: {str(e)}")