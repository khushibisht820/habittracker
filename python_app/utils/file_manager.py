# ══════════════════════════════════════════
# utils/file_manager.py
# Unit 3: File Handling & Exception Handling
# ══════════════════════════════════════════

import csv
import os
from datetime import datetime

EXPORT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')


class FileManager:
    """Handles CSV import/export with full exception handling. (Unit 3)"""

    @staticmethod
    def export_habits_csv(habits, logs, filename=None):
        """Export habit logs to a CSV file."""
        os.makedirs(EXPORT_DIR, exist_ok=True)
        if not filename:
            stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = os.path.join(EXPORT_DIR, f'habit_export_{stamp}.csv')

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Habit', 'Emoji', 'Completed'])
                for log in logs:
                    writer.writerow([
                        log.get('log_date', ''),
                        log.get('name', ''),
                        log.get('emoji', ''),
                        'Yes' if log.get('completed') else 'No'
                    ])
            return filename
        except PermissionError:
            raise PermissionError(f"Cannot write to file: {filename}")
        except OSError as e:
            raise OSError(f"File export failed: {e}")

    @staticmethod
    def import_habits_csv(filename):
        """Import habit names from a CSV file."""
        if not os.path.exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")

        habits = []
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    name = row.get('Habit') or row.get('habit') or row.get('name', '')
                    if name.strip():
                        habits.append(name.strip())
        except UnicodeDecodeError:
            raise ValueError("File encoding not supported. Use UTF-8.")
        except csv.Error as e:
            raise ValueError(f"CSV parsing error: {e}")

        return habits

    @staticmethod
    def export_summary_txt(user_name, summary, filename=None):
        """Export a plain-text monthly summary."""
        os.makedirs(EXPORT_DIR, exist_ok=True)
        if not filename:
            stamp = datetime.now().strftime('%Y%m%d')
            filename = os.path.join(EXPORT_DIR, f'summary_{stamp}.txt')

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"🌸 BLOOM — Habit Tracker Summary\n")
                f.write(f"User: {user_name}\n")
                f.write(f"Generated: {datetime.now().strftime('%d %b %Y %H:%M')}\n")
                f.write("─" * 40 + "\n")
                for key, val in summary.items():
                    f.write(f"{key}: {val}\n")
            return filename
        except OSError as e:
            raise OSError(f"Summary export failed: {e}")
