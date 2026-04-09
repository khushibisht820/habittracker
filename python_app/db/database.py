# ══════════════════════════════════════════
# db/database.py — DatabaseManager Class
# Unit 4: Data Connectivity | Unit 5: OOP
# ══════════════════════════════════════════

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'habits.db')

class DatabaseManager:
    """Handles all SQLite database operations. (Unit 4 + Unit 5)"""

    def __init__(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        self.conn = None
        self.connect()
        self.create_tables()

    def connect(self):
        """Establish database connection."""
        try:
            self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        except sqlite3.Error as e:
            raise ConnectionError(f"Database connection failed: {e}")

    def create_tables(self):
        """Create all necessary tables."""
        sql = """
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            avatar     TEXT DEFAULT '🌸',
            created_at TEXT DEFAULT (date('now'))
        );

        CREATE TABLE IF NOT EXISTS habits (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id   INTEGER REFERENCES users(id),
            name      TEXT NOT NULL,
            emoji     TEXT DEFAULT '🌸',
            color     TEXT DEFAULT '#f4a9a8',
            is_active INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS habit_logs (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id  INTEGER REFERENCES habits(id),
            log_date  TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS journal_entries (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER REFERENCES users(id),
            entry_date TEXT NOT NULL,
            gratitude  TEXT,
            wins       TEXT
        );
        """
        try:
            self.conn.executescript(sql)
            self.conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Table creation failed: {e}")

    # ── USER OPERATIONS ──────────────────────
    def get_or_create_user(self, name):
        """Get existing user or create new one."""
        cur = self.conn.execute("SELECT * FROM users WHERE name=?", (name,))
        row = cur.fetchone()
        if row:
            return dict(row)
        self.conn.execute("INSERT INTO users (name) VALUES (?)", (name,))
        self.conn.commit()
        cur = self.conn.execute("SELECT * FROM users WHERE name=?", (name,))
        return dict(cur.fetchone())

    # ── HABIT OPERATIONS ─────────────────────
    def get_habits(self, user_id):
        cur = self.conn.execute(
            "SELECT * FROM habits WHERE user_id=? AND is_active=1", (user_id,))
        return [dict(r) for r in cur.fetchall()]

    def add_habit(self, user_id, name, emoji='🌸', color='#f4a9a8'):
        self.conn.execute(
            "INSERT INTO habits (user_id, name, emoji, color) VALUES (?,?,?,?)",
            (user_id, name, emoji, color))
        self.conn.commit()

    def delete_habit(self, habit_id):
        self.conn.execute(
            "UPDATE habits SET is_active=0 WHERE id=?", (habit_id,))
        self.conn.commit()

    # ── LOG OPERATIONS ───────────────────────
    def toggle_log(self, habit_id, date):
        """Toggle completion status for a habit on a date."""
        cur = self.conn.execute(
            "SELECT id, completed FROM habit_logs WHERE habit_id=? AND log_date=?",
            (habit_id, date))
        row = cur.fetchone()
        if row:
            new_val = 0 if row['completed'] else 1
            self.conn.execute(
                "UPDATE habit_logs SET completed=? WHERE id=?", (new_val, row['id']))
        else:
            self.conn.execute(
                "INSERT INTO habit_logs (habit_id, log_date, completed) VALUES (?,?,1)",
                (habit_id, date))
        self.conn.commit()

    def get_logs_for_date(self, user_id, date):
        cur = self.conn.execute("""
            SELECT h.id, h.name, h.emoji, h.color,
                   COALESCE(l.completed, 0) AS completed
            FROM habits h
            LEFT JOIN habit_logs l ON h.id=l.habit_id AND l.log_date=?
            WHERE h.user_id=? AND h.is_active=1
        """, (date, user_id))
        return [dict(r) for r in cur.fetchall()]

    def get_weekly_data(self, user_id):
        """Returns list of (date, completion_pct) for last 7 days."""
        cur = self.conn.execute("""
            SELECT l.log_date,
                   COUNT(DISTINCT l.habit_id) as done,
                   (SELECT COUNT(*) FROM habits WHERE user_id=? AND is_active=1) as total
            FROM habit_logs l
            JOIN habits h ON h.id=l.habit_id
            WHERE h.user_id=? AND l.completed=1
              AND l.log_date >= date('now','-6 days')
            GROUP BY l.log_date
        """, (user_id, user_id))
        return [dict(r) for r in cur.fetchall()]

    def get_monthly_summary(self, user_id):
        cur = self.conn.execute("""
            SELECT COUNT(DISTINCT l.log_date) as active_days,
                   SUM(l.completed) as total_done
            FROM habit_logs l
            JOIN habits h ON h.id=l.habit_id
            WHERE h.user_id=?
              AND l.log_date >= date('now','-29 days')
        """, (user_id,))
        return dict(cur.fetchone())

    # ── JOURNAL OPERATIONS ───────────────────
    def save_journal(self, user_id, date, gratitude, wins):
        cur = self.conn.execute(
            "SELECT id FROM journal_entries WHERE user_id=? AND entry_date=?",
            (user_id, date))
        row = cur.fetchone()
        if row:
            self.conn.execute(
                "UPDATE journal_entries SET gratitude=?, wins=? WHERE id=?",
                (gratitude, wins, row['id']))
        else:
            self.conn.execute(
                "INSERT INTO journal_entries (user_id, entry_date, gratitude, wins) VALUES (?,?,?,?)",
                (user_id, date, gratitude, wins))
        self.conn.commit()

    def get_journals(self, user_id, limit=10):
        cur = self.conn.execute(
            "SELECT * FROM journal_entries WHERE user_id=? ORDER BY entry_date DESC LIMIT ?",
            (user_id, limit))
        return [dict(r) for r in cur.fetchall()]

    def close(self):
        if self.conn:
            self.conn.close()
