# ══════════════════════════════════════════
# models/habit.py  |  Unit 5: OOP Classes
# ══════════════════════════════════════════

class User:
    """Represents a user of the app."""
    def __init__(self, id, name, avatar='🌸', created_at=None):
        self.id         = id
        self.name       = name
        self.avatar     = avatar
        self.created_at = created_at

    def __str__(self):
        return f"User({self.name})"

    def __repr__(self):
        return f"User(id={self.id}, name={self.name!r})"


class Habit:
    """Represents a single trackable habit."""
    def __init__(self, id, user_id, name, emoji='🌸', color='#f4a9a8', is_active=1):
        self.id        = id
        self.user_id   = user_id
        self.name      = name
        self.emoji     = emoji
        self.color     = color
        self.is_active = is_active

    def display_name(self):
        return f"{self.emoji}  {self.name}"

    def __str__(self):
        return f"Habit({self.name})"

    def __repr__(self):
        return f"Habit(id={self.id}, name={self.name!r}, emoji={self.emoji!r})"


class HabitLog:
    """Represents a habit completion record for a specific date."""
    def __init__(self, habit_id, log_date, completed=False):
        self.habit_id  = habit_id
        self.log_date  = log_date
        self.completed = completed

    def mark_complete(self):
        self.completed = True

    def mark_incomplete(self):
        self.completed = False

    def __str__(self):
        status = '✅' if self.completed else '○'
        return f"HabitLog({self.log_date}: {status})"

    def __repr__(self):
        return f"HabitLog(habit_id={self.habit_id}, date={self.log_date!r}, done={self.completed})"
