# ══════════════════════════════════════════
# main.py — Bloom Habit Tracker (Tkinter)
# Covers: Unit 1,2,3,4,5,6
# Run: python main.py
# ══════════════════════════════════════════

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import datetime, timedelta
import sys, os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from db.database import DatabaseManager
from models.habit import User, Habit, HabitLog
from utils.file_manager import FileManager

# ── THEME (Unit 1: variables) ─────────────
COLORS = {
    'bg':       '#fce4d6',
    'bg2':      '#f9d7e6',
    'card':     '#fff7f4',
    'rose':     '#f4a9a8',
    'mauve':    '#d4a5c9',
    'mint':     '#a8dcd1',
    'lavender': '#c9bfe8',
    'text':     '#5c3d3a',
    'text_mid': '#8c6060',
    'text_soft':'#b38080',
    'white':    '#ffffff',
    'green':    '#a8dcd1',
}

QUOTES = [
    "Believe in yourself and you will be unstoppable. 🌸",
    "Small steps every day lead to big changes.",
    "Progress, not perfection. ✨",
    "You are doing better than you think. 💖",
    "Consistency is the magic ingredient. 🌱",
]

HABIT_EMOJIS  = ['🌸','💧','📖','🧘','🏃','🥗','😴','🌿','💪','✍️','🎯','☀️']
HABIT_COLORS  = ['#f4a9a8','#d4a5c9','#a8dcd1','#c9bfe8','#ffd6a5','#fdcfe8','#b5ead7']


# ══════════════════════════════════════════
#  Unit 5 — BaseView class (OOP)
# ══════════════════════════════════════════
class BaseView(tk.Frame):
    """Parent class for all view frames. (Unit 5: Inheritance)"""
    def __init__(self, parent, db, user, **kw):
        super().__init__(parent, bg=COLORS['bg'], **kw)
        self.db   = db
        self.user = user

    def render(self):
        raise NotImplementedError

    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.render()

    def make_card(self, parent, **kw):
        """Reusable rounded card frame."""
        return tk.Frame(parent, bg=COLORS['card'],
                        relief='flat', bd=0, **kw)


# ══════════════════════════════════════════
#  Unit 4 — LoginView
# ══════════════════════════════════════════
class LoginView(tk.Frame):
    def __init__(self, parent, on_login):
        super().__init__(parent, bg=COLORS['bg2'])
        self.on_login = on_login
        self.render()

    def render(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        card = tk.Frame(self, bg=COLORS['card'], padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor='center', width=380)

        tk.Label(card, text='🌸', font=('Helvetica', 52), bg=COLORS['card']).pack(pady=(0,8))
        tk.Label(card, text='Welcome to Bloom', font=('Helvetica', 22, 'bold'),
                 bg=COLORS['card'], fg=COLORS['text']).pack()
        tk.Label(card, text='Your personal habit garden', font=('Helvetica', 11),
                 bg=COLORS['card'], fg=COLORS['text_soft']).pack(pady=(4,20))

        self.name_var = tk.StringVar()
        entry = ttk.Entry(card, textvariable=self.name_var, font=('Helvetica', 13),
                          justify='center')
        entry.pack(fill='x', pady=(0,16), ipady=8)
        entry.focus()
        entry.bind('<Return>', lambda e: self._login())

        btn = tk.Button(card, text='Start Blooming ✨',
                        font=('Helvetica', 12, 'bold'),
                        bg=COLORS['rose'], fg='white',
                        relief='flat', cursor='hand2',
                        command=self._login, pady=10)
        btn.pack(fill='x')

        tk.Label(card, text='No account needed · Data saved locally',
                 font=('Helvetica', 9), bg=COLORS['card'],
                 fg=COLORS['text_soft']).pack(pady=(12,0))

    def _login(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning('Oops!', 'Please enter your name 🌸')
            return
        self.on_login(name)


# ══════════════════════════════════════════
#  Dashboard View
# ══════════════════════════════════════════
class DashboardView(BaseView):
    def render(self):
        today_str = datetime.now().strftime('%Y-%m-%d')
        logs = self.db.get_logs_for_date(self.user['id'], today_str)

        # Header
        frame_top = tk.Frame(self, bg=COLORS['bg'], pady=12, padx=16)
        frame_top.pack(fill='x')

        h = datetime.now().hour
        greet = 'Good morning' if h < 12 else ('Good afternoon' if h < 17 else 'Good evening')
        tk.Label(frame_top, text=f"{greet}, {self.user['name']}! 🌸",
                 font=('Helvetica', 18, 'bold'), bg=COLORS['bg'], fg=COLORS['text']).pack(anchor='w')
        tk.Label(frame_top, text=datetime.now().strftime('%A, %d %B %Y'),
                 font=('Helvetica', 10), bg=COLORS['bg'], fg=COLORS['text_soft']).pack(anchor='w')

        # Quote card
        qcard = self.make_card(self, padx=16, pady=12)
        qcard.pack(fill='x', padx=16, pady=(0,12))
        q = QUOTES[datetime.now().day % len(QUOTES)]
        tk.Label(qcard, text=f'💫  {q}', font=('Helvetica', 11, 'italic'),
                 bg=COLORS['card'], fg=COLORS['text'], wraplength=480,
                 justify='left').pack(anchor='w')

        # Stats row (Unit 2: list comprehension)
        done_count = sum(1 for l in logs if l['completed'])
        total      = len(logs)
        pct        = int(done_count / total * 100) if total else 0

        stats_frame = tk.Frame(self, bg=COLORS['bg'])
        stats_frame.pack(fill='x', padx=16, pady=(0,12))
        stats = [
            ('🔥', str(self._streak()), 'Streak'),
            ('✅', str(done_count), 'Done Today'),
            ('🌸', str(total), 'Total Habits'),
            ('📊', f'{pct}%', 'Today'),
        ]
        for emoji, val, label in stats:
            sc = self.make_card(stats_frame, padx=14, pady=10)
            sc.pack(side='left', expand=True, fill='x', padx=4)
            tk.Label(sc, text=emoji, font=('Helvetica',18), bg=COLORS['card']).pack()
            tk.Label(sc, text=val, font=('Helvetica',16,'bold'),
                     bg=COLORS['card'], fg=COLORS['rose']).pack()
            tk.Label(sc, text=label, font=('Helvetica',8),
                     bg=COLORS['card'], fg=COLORS['text_soft']).pack()

        # Today's habits
        tk.Label(self, text="Today's Habits", font=('Helvetica', 13, 'bold'),
                 bg=COLORS['bg'], fg=COLORS['text']).pack(anchor='w', padx=16, pady=(4,6))

        scroll_frame = tk.Frame(self, bg=COLORS['bg'])
        scroll_frame.pack(fill='both', expand=True, padx=16)

        for habit in logs:
            self._habit_row(scroll_frame, habit, today_str)

    def _habit_row(self, parent, habit, date):
        row = self.make_card(parent, padx=12, pady=8)
        row.pack(fill='x', pady=3)
        done = habit['completed']
        color = COLORS['green'] if done else COLORS['rose']
        check_text = '✓' if done else '○'

        tk.Label(row, text=check_text, font=('Helvetica',14,'bold'),
                 bg=COLORS['card'], fg=color, width=2).pack(side='left')
        tk.Label(row, text=f"{habit['emoji']}  {habit['name']}",
                 font=('Helvetica', 11, 'overstrike' if done else 'normal'),
                 bg=COLORS['card'], fg=COLORS['text_soft'] if done else COLORS['text']).pack(side='left', padx=8)

        btn = tk.Button(row,
            text='Done ✓' if not done else 'Undo',
            font=('Helvetica', 9, 'bold'),
            bg=color, fg='white', relief='flat',
            cursor='hand2', padx=10, pady=3,
            command=lambda hid=habit['id']: self._toggle(hid, date))
        btn.pack(side='right')

    def _toggle(self, habit_id, date):
        self.db.toggle_log(habit_id, date)
        self.refresh()

    def _streak(self):
        streak = 0
        habits = self.db.get_habits(self.user['id'])
        if not habits: return 0
        d = datetime.now()
        while True:
            key = d.strftime('%Y-%m-%d')
            logs = self.db.get_logs_for_date(self.user['id'], key)
            if any(l['completed'] for l in logs):
                streak += 1
                d -= timedelta(days=1)
            else:
                break
        return streak


# ══════════════════════════════════════════
#  Habits Management View
# ══════════════════════════════════════════
class HabitsView(BaseView):
    def render(self):
        header = tk.Frame(self, bg=COLORS['bg'], padx=16, pady=12)
        header.pack(fill='x')
        tk.Label(header, text='My Habits 🌱', font=('Helvetica',18,'bold'),
                 bg=COLORS['bg'], fg=COLORS['text']).pack(side='left')
        tk.Button(header, text='+ Add Habit', font=('Helvetica',10,'bold'),
                  bg=COLORS['rose'], fg='white', relief='flat',
                  cursor='hand2', padx=12, pady=6,
                  command=self._add_dialog).pack(side='right')

        habits = self.db.get_habits(self.user['id'])
        if not habits:
            tk.Label(self, text='🌱\nNo habits yet!\nClick "+ Add Habit" to start.',
                     font=('Helvetica',12), bg=COLORS['bg'],
                     fg=COLORS['text_soft'], justify='center').pack(expand=True)
            return

        today_str = datetime.now().strftime('%Y-%m-%d')
        logs = self.db.get_logs_for_date(self.user['id'], today_str)
        log_map = {l['id']: l['completed'] for l in logs}

        # Grid of habit cards (Unit 2: iteration)
        grid = tk.Frame(self, bg=COLORS['bg'])
        grid.pack(fill='both', expand=True, padx=16, pady=8)
        for i, h in enumerate(habits):
            col = i % 2
            row_idx = i // 2
            self._habit_card(grid, h, log_map.get(h['id'], 0), today_str).grid(
                row=row_idx, column=col, padx=6, pady=6, sticky='nsew')
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

    def _habit_card(self, parent, h, done, date):
        card = self.make_card(parent, padx=14, pady=12)
        tk.Label(card, text=h['emoji'], font=('Helvetica',26),
                 bg=COLORS['card']).pack()
        tk.Label(card, text=h['name'], font=('Helvetica',11,'bold'),
                 bg=COLORS['card'], fg=COLORS['text'], wraplength=160).pack(pady=(4,8))

        color = COLORS['green'] if done else COLORS['rose']
        btn_text = '✅ Done!' if done else '◯ Mark Done'
        tk.Button(card, text=btn_text, font=('Helvetica',9,'bold'),
                  bg=color, fg='white', relief='flat', cursor='hand2',
                  padx=8, pady=4,
                  command=lambda: self._toggle_and_refresh(h['id'], date)).pack(fill='x')
        tk.Button(card, text='🗑 Delete', font=('Helvetica',8),
                  bg=COLORS['bg'], fg=COLORS['text_soft'], relief='flat',
                  cursor='hand2', pady=2,
                  command=lambda: self._delete(h['id'])).pack(fill='x', pady=(4,0))
        return card

    def _toggle_and_refresh(self, habit_id, date):
        self.db.toggle_log(habit_id, date)
        self.refresh()

    def _delete(self, habit_id):
        if messagebox.askyesno('Delete', 'Delete this habit?'):
            self.db.delete_habit(habit_id)
            self.refresh()

    def _add_dialog(self):
        dlg = tk.Toplevel(self)
        dlg.title('Add New Habit')
        dlg.configure(bg=COLORS['card'])
        dlg.resizable(False, False)
        dlg.geometry('360x280')
        dlg.grab_set()

        tk.Label(dlg, text='🌱 New Habit', font=('Helvetica',15,'bold'),
                 bg=COLORS['card'], fg=COLORS['text']).pack(pady=(20,8))

        name_var = tk.StringVar()
        entry = ttk.Entry(dlg, textvariable=name_var, font=('Helvetica',12), justify='center')
        entry.pack(fill='x', padx=30, ipady=7)
        entry.focus()

        tk.Label(dlg, text='Choose emoji:', font=('Helvetica',9),
                 bg=COLORS['card'], fg=COLORS['text_soft']).pack(pady=(12,4))
        emoji_var = tk.StringVar(value='🌸')
        ef = tk.Frame(dlg, bg=COLORS['card'])
        ef.pack()
        for em in HABIT_EMOJIS[:8]:
            rb = tk.Radiobutton(ef, text=em, variable=emoji_var, value=em,
                                font=('Helvetica',14), bg=COLORS['card'],
                                indicator=0, relief='flat', cursor='hand2',
                                selectcolor=COLORS['rose'], padx=3)
            rb.pack(side='left')

        def save():
            name = name_var.get().strip()
            if not name:
                messagebox.showwarning('Oops', 'Enter a habit name!', parent=dlg)
                return
            self.db.add_habit(self.user['id'], name, emoji_var.get())
            dlg.destroy()
            self.refresh()

        entry.bind('<Return>', lambda e: save())
        tk.Button(dlg, text='Add Habit 🌸', font=('Helvetica',11,'bold'),
                  bg=COLORS['rose'], fg='white', relief='flat',
                  cursor='hand2', pady=8, command=save).pack(fill='x', padx=30, pady=16)


# ══════════════════════════════════════════
#  Unit 6 — Progress / Charts View
# ══════════════════════════════════════════
class ProgressView(BaseView):
    def render(self):
        try:
            import matplotlib
            matplotlib.use('TkAgg')
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            self._render_charts(Figure, FigureCanvasTkAgg)
        except ImportError:
            self._render_no_matplotlib()

    def _render_charts(self, Figure, FigureCanvasTkAgg):
        tk.Label(self, text='Progress 📊', font=('Helvetica',18,'bold'),
                 bg=COLORS['bg'], fg=COLORS['text']).pack(anchor='w', padx=16, pady=(12,8))

        weekly = self.db.get_weekly_data(self.user['id'])
        habits = self.db.get_habits(self.user['id'])

        # ── Figure with 2 subplots (Unit 6: matplotlib)
        fig = Figure(figsize=(6, 5), facecolor=COLORS['bg'])
        fig.subplots_adjust(hspace=0.5)

        # Weekly bar chart
        ax1 = fig.add_subplot(211)
        ax1.set_facecolor(COLORS['card'])
        ax1.set_title('Weekly Completion %', fontsize=11,
                      color=COLORS['text'], pad=8)

        days_map = {}
        for row in weekly:
            total = row['total'] or 1
            days_map[row['log_date']] = round(row['done'] / total * 100)

        labels, vals, bar_colors = [], [], []
        pastel = ['#f4a9a8','#d4a5c9','#a8dcd1','#c9bfe8','#ffd6a5','#fdcfe8','#b5ead7']
        for i in range(6, -1, -1):
            d = datetime.now() - timedelta(days=i)
            k = d.strftime('%Y-%m-%d')
            labels.append(d.strftime('%a'))
            vals.append(days_map.get(k, 0))
            bar_colors.append(pastel[i % len(pastel)])

        bars = ax1.bar(labels, vals, color=bar_colors, edgecolor='none')
        ax1.set_ylim(0, 110)
        ax1.set_ylabel('%', fontsize=8, color=COLORS['text_mid'])
        ax1.tick_params(colors=COLORS['text_mid'], labelsize=8)
        ax1.spines[:].set_visible(False)
        for bar, val in zip(bars, vals):
            if val > 0:
                ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                         f'{val}%', ha='center', va='bottom', fontsize=7,
                         color=COLORS['text_mid'])

        # Habit pie chart
        ax2 = fig.add_subplot(212)
        ax2.set_facecolor(COLORS['card'])
        ax2.set_title("Today's Habit Split", fontsize=11, color=COLORS['text'], pad=8)

        today_str = datetime.now().strftime('%Y-%m-%d')
        logs = self.db.get_logs_for_date(self.user['id'], today_str)
        done_names  = [l['name'] for l in logs if l['completed']]
        undone_names = [l['name'] for l in logs if not l['completed']]

        if logs:
            sizes = [len(done_names), len(undone_names)]
            labels_p = [f"Done ({len(done_names)})", f"Pending ({len(undone_names)})"]
            pcolors = [COLORS['mint'], COLORS['rose']]
            ax2.pie(sizes, labels=labels_p, colors=pcolors,
                    autopct='%1.0f%%', startangle=90,
                    textprops={'color': COLORS['text'], 'fontsize': 9},
                    wedgeprops={'edgecolor': 'none'})
        else:
            ax2.text(0.5, 0.5, 'No habits yet!', ha='center',
                     va='center', color=COLORS['text_soft'], fontsize=11)
            ax2.axis('off')

        canvas = FigureCanvasTkAgg(fig, master=self)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, padx=16, pady=8)

        # Monthly summary
        summary = self.db.get_monthly_summary(self.user['id'])
        sframe = tk.Frame(self, bg=COLORS['bg'])
        sframe.pack(fill='x', padx=16, pady=(0,12))
        for emoji, key, label in [
            ('📅','active_days','Active Days'),
            ('✅','total_done','Total Done'),
        ]:
            sc = self.make_card(sframe, padx=14, pady=8)
            sc.pack(side='left', expand=True, fill='x', padx=4)
            tk.Label(sc, text=emoji, font=('Helvetica',18), bg=COLORS['card']).pack()
            tk.Label(sc, text=str(summary.get(key) or 0),
                     font=('Helvetica',16,'bold'), bg=COLORS['card'],
                     fg=COLORS['rose']).pack()
            tk.Label(sc, text=label, font=('Helvetica',8),
                     bg=COLORS['card'], fg=COLORS['text_soft']).pack()

        # Export button
        tk.Button(self, text='📥 Export to CSV',
                  font=('Helvetica',10,'bold'),
                  bg=COLORS['lavender'], fg=COLORS['text'], relief='flat',
                  cursor='hand2', pady=6, command=self._export).pack(pady=(0,12))

    def _render_no_matplotlib(self):
        tk.Label(self, text='📊 Progress',
                 font=('Helvetica',18,'bold'), bg=COLORS['bg'], fg=COLORS['text']).pack(pady=20)
        tk.Label(self, text='Install matplotlib for charts:\npip install matplotlib',
                 font=('Helvetica',11), bg=COLORS['bg'], fg=COLORS['text_soft'],
                 justify='center').pack()

    def _export(self):
        """Export to CSV — Unit 3: File Handling"""
        today_str = datetime.now().strftime('%Y-%m-%d')
        logs = self.db.get_logs_for_date(self.user['id'], today_str)
        try:
            path = FileManager.export_habits_csv([], logs)
            messagebox.showinfo('Exported!', f'Saved to:\n{path}')
        except (OSError, PermissionError) as e:
            messagebox.showerror('Export Failed', str(e))


# ══════════════════════════════════════════
#  Journal View
# ══════════════════════════════════════════
class JournalView(BaseView):
    def render(self):
        tk.Label(self, text='Journal 💖', font=('Helvetica',18,'bold'),
                 bg=COLORS['bg'], fg=COLORS['text']).pack(anchor='w', padx=16, pady=(12,8))

        form = self.make_card(self, padx=16, pady=12)
        form.pack(fill='x', padx=16, pady=(0,12))

        tk.Label(form, text='✨ Today\'s Gratitude', font=('Helvetica',10,'bold'),
                 bg=COLORS['card'], fg=COLORS['text_mid']).pack(anchor='w')
        self.gratitude_txt = tk.Text(form, height=3, font=('Helvetica',10),
                                      bg=COLORS['bg'], relief='flat', pady=4)
        self.gratitude_txt.pack(fill='x', pady=(4,10))

        tk.Label(form, text='🏆 Today\'s Wins', font=('Helvetica',10,'bold'),
                 bg=COLORS['card'], fg=COLORS['text_mid']).pack(anchor='w')
        self.wins_txt = tk.Text(form, height=3, font=('Helvetica',10),
                                 bg=COLORS['bg'], relief='flat', pady=4)
        self.wins_txt.pack(fill='x', pady=(4,10))

        tk.Button(form, text='Save Entry 💾', font=('Helvetica',11,'bold'),
                  bg=COLORS['rose'], fg='white', relief='flat',
                  cursor='hand2', pady=8, command=self._save).pack(fill='x')

        tk.Label(self, text='Past Entries', font=('Helvetica',13,'bold'),
                 bg=COLORS['bg'], fg=COLORS['text']).pack(anchor='w', padx=16, pady=(4,6))

        entries = self.db.get_journals(self.user['id'])
        for entry in entries:
            ecard = self.make_card(self, padx=14, pady=10)
            ecard.pack(fill='x', padx=16, pady=3)
            tk.Label(ecard, text=f"📅 {entry['entry_date']}",
                     font=('Helvetica',9,'bold'), bg=COLORS['card'],
                     fg=COLORS['text_soft']).pack(anchor='w')
            if entry.get('gratitude'):
                tk.Label(ecard, text=f"✨ {entry['gratitude']}",
                         font=('Helvetica',9), bg=COLORS['card'],
                         fg=COLORS['text'], wraplength=500, justify='left').pack(anchor='w')
            if entry.get('wins'):
                tk.Label(ecard, text=f"🏆 {entry['wins']}",
                         font=('Helvetica',9), bg=COLORS['card'],
                         fg=COLORS['text'], wraplength=500, justify='left').pack(anchor='w')

    def _save(self):
        """Save journal entry — Unit 3: exception handling"""
        gratitude = self.gratitude_txt.get('1.0', 'end').strip()
        wins      = self.wins_txt.get('1.0', 'end').strip()
        if not gratitude and not wins:
            messagebox.showwarning('Oops!', 'Please write something first 💖')
            return
        try:
            today_str = datetime.now().strftime('%Y-%m-%d')
            self.db.save_journal(self.user['id'], today_str, gratitude, wins)
            messagebox.showinfo('Saved!', '💖 Journal entry saved!')
            self.refresh()
        except Exception as e:
            messagebox.showerror('Error', f'Could not save: {e}')


# ══════════════════════════════════════════
#  Main App Controller (Unit 5: OOP)
# ══════════════════════════════════════════
class BloomApp:
    """Main application controller."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title('🌸 Bloom — Daily Habit Tracker')
        self.root.geometry('800x600')
        self.root.configure(bg=COLORS['bg'])
        self.root.minsize(640, 480)

        self.db   = DatabaseManager()
        self.user = None

        self._setup_styles()
        self._show_login()

    def _setup_styles(self):
        style = ttk.Style()
        style.configure('TEntry', fieldbackground=COLORS['card'],
                        borderwidth=0, padding=5)

    def _show_login(self):
        self.login_frame = LoginView(self.root, on_login=self._on_login)
        self.login_frame.pack(fill='both', expand=True)

    def _on_login(self, name):
        """Callback after login. (Unit 1: functions)"""
        self.user = self.db.get_or_create_user(name)
        self.login_frame.pack_forget()
        self._build_main_layout()

    def _build_main_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=COLORS['card'], width=180)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Brand
        tk.Label(self.sidebar, text='🌸  Bloom',
                 font=('Helvetica',16,'bold','italic'),
                 bg=COLORS['card'], fg=COLORS['text']).pack(pady=(20,4), padx=12)

        tk.Label(self.sidebar, text=f"👤 {self.user['name']}",
                 font=('Helvetica',9), bg=COLORS['rose'],
                 fg='white', pady=5).pack(fill='x', padx=12, pady=(0,16))

        self.nav_btns = {}
        nav_items = [
            ('dashboard', '🏠  My Day'),
            ('habits',    '🌱  Habits'),
            ('progress',  '📊  Progress'),
            ('journal',   '💖  Journal'),
        ]
        for key, label in nav_items:
            btn = tk.Button(self.sidebar, text=label,
                            font=('Helvetica',10,'bold'),
                            bg=COLORS['card'], fg=COLORS['text_mid'],
                            relief='flat', cursor='hand2',
                            anchor='w', padx=16, pady=10,
                            command=lambda k=key: self._switch(k))
            btn.pack(fill='x', pady=1)
            self.nav_btns[key] = btn

        tk.Button(self.sidebar, text='← Logout',
                  font=('Helvetica',9), bg=COLORS['card'],
                  fg=COLORS['text_soft'], relief='flat', cursor='hand2',
                  command=self._logout).pack(side='bottom', fill='x', pady=12, padx=12)

        # Content area
        self.content = tk.Frame(self.root, bg=COLORS['bg'])
        self.content.pack(side='right', fill='both', expand=True)

        self.current_view = None
        self._switch('dashboard')

    def _switch(self, tab):
        if self.current_view:
            self.current_view.pack_forget()

        # Highlight active nav
        for k, btn in self.nav_btns.items():
            btn.configure(bg=COLORS['rose'] if k == tab else COLORS['card'],
                          fg='white' if k == tab else COLORS['text_mid'])

        view_map = {
            'dashboard': DashboardView,
            'habits':    HabitsView,
            'progress':  ProgressView,
            'journal':   JournalView,
        }
        view_cls = view_map[tab]
        view = view_cls(self.content, self.db, self.user)
        view.pack(fill='both', expand=True)
        view.render()
        self.current_view = view

    def _logout(self):
        if self.current_view:
            self.current_view.pack_forget()
        self.sidebar.pack_forget()
        self.content.pack_forget()
        self._show_login()

    def run(self):
        self.root.protocol('WM_DELETE_WINDOW', self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self.db.close()
        self.root.destroy()


# ── Entry point (Unit 1) ─────────────────
if __name__ == '__main__':
    app = BloomApp()
    app.run()
