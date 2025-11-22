import sqlite3
from datetime import datetime
from models import TaskStatus, User, Task


class Database:
    def __init__(self, db_name="workplace.db"):
        self.db_name = db_name
        self.init_database()

    def init_database(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('manager', 'operator'))
            )
        ''')

        # Таблица задач
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                assigned_to INTEGER NOT NULL,
                assigned_by INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                started_at TEXT,
                completed_at TEXT,
                FOREIGN KEY (assigned_to) REFERENCES users (user_id),
                FOREIGN KEY (assigned_by) REFERENCES users (user_id)
            )
        ''')

        # Создаем тестовых пользователей если их нет
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("manager1", "123", "manager")
            )
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("operator1", "123", "operator")
            )
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("operator2", "123", "operator")
            )

        conn.commit()
        conn.close()

    def get_user(self, username, password):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, username, password, role FROM users WHERE username = ? AND password = ?",
            (username, password)
        )
        row = cursor.fetchone()
        conn.close()

        if row:
            return User(row[0], row[1], row[2], row[3])
        return None

    def get_operators(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, username FROM users WHERE role = 'operator'"
        )
        operators = cursor.fetchall()
        conn.close()
        return operators

    def create_task(self, task):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (title, description, assigned_to, assigned_by, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (task.title, task.description, task.assigned_to, task.assigned_by,
              task.status.value, task.created_at.isoformat()))
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task_id

    def get_operator_tasks(self, operator_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.task_id, t.title, t.description, t.status, u.username as assigned_by_name
            FROM tasks t
            JOIN users u ON t.assigned_by = u.user_id
            WHERE t.assigned_to = ? AND t.status != 'выполнена'
            ORDER BY t.created_at DESC
        ''', (operator_id,))
        tasks = cursor.fetchall()
        conn.close()
        return tasks

    def get_all_tasks(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.task_id, t.title, t.description, t.status, 
                   u1.username as operator_name, u2.username as manager_name,
                   t.created_at, t.started_at, t.completed_at
            FROM tasks t
            JOIN users u1 ON t.assigned_to = u1.user_id
            JOIN users u2 ON t.assigned_by = u2.user_id
            ORDER BY t.created_at DESC
        ''')
        tasks = cursor.fetchall()
        conn.close()
        return tasks

    def start_task(self, task_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE tasks 
            SET status = ?, started_at = ?
            WHERE task_id = ?
        ''', (TaskStatus.IN_PROGRESS.value, datetime.now().isoformat(), task_id))
        conn.commit()
        conn.close()

    def complete_task(self, task_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE tasks 
            SET status = ?, completed_at = ?
            WHERE task_id = ?
        ''', (TaskStatus.COMPLETED.value, datetime.now().isoformat(), task_id))
        conn.commit()
        conn.close()