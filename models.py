from datetime import datetime
from enum import Enum

class TaskStatus(Enum):
    ASSIGNED = "назначена"
    IN_PROGRESS = "в работе"
    COMPLETED = "выполнена"
    CANCELLED = "отменена"

class User:
    def __init__(self, user_id, username, password, role):
        self.user_id = user_id
        self.username = username
        self.password = password
        self.role = role  # 'manager' или 'operator'

class Task:
    def __init__(self, task_id, title, description, assigned_to, assigned_by,
                 status=TaskStatus.ASSIGNED, created_at=None, started_at=None,
                 completed_at=None):
        self.task_id = task_id
        self.title = title
        self.description = description
        self.assigned_to = assigned_to  # ID оператора
        self.assigned_by = assigned_by  # ID руководителя
        self.status = status
        self.created_at = created_at or datetime.now()
        self.started_at = started_at
        self.completed_at = completed_at