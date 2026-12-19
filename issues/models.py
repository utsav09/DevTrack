from abc import ABC, abstractmethod


class BaseEntity(ABC):
    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return vars(self).copy()

    @staticmethod
    def check_id(value):
        if type(value) is not int:
            raise ValueError("ID must be an integer")


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        self.check_id(self.id)
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Name cannot be empty")
        if not isinstance(self.email, str) or "@" not in self.email:
            raise ValueError("Invalid email")
        if not isinstance(self.team, str):
            raise ValueError("Team must be text")


class Issue(BaseEntity):
    statuses = ("open", "in_progress", "resolved", "closed")
    priorities = ("low", "medium", "high", "critical")

    def __init__(self, id, title, description, status, priority, reporter_id):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id

    def validate(self):
        self.check_id(self.id)
        self.check_id(self.reporter_id)
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Title cannot be empty")
        if not isinstance(self.description, str):
            raise ValueError("Description must be text")
        if self.status not in self.statuses:
            raise ValueError("Invalid status")
        if self.priority not in self.priorities:
            raise ValueError("Invalid priority")

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"
