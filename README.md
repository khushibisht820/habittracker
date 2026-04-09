# habittracker 
## Complete Implementation Guide for TRAE

---

## 📁 Project Structure

```
habit_tracker/
│
├── index.html          ← Web App (open in browser)
├── style.css           ← Styles (soft-girl theme)
├── app.js              ← Web App logic
│
└── python_app/
    ├── main.py         ← ▶ RUN THIS for Desktop App
    ├── db/
    │   └── database.py
    ├── models/
    │   └── habit.py
    ├── utils/
    │   └── file_manager.py
    └── data/           ← Auto-created on first run
        └── habits.db
```

---

## 🚀 TRAE Setup Guide (Step by Step)

### Step 1 — Open TRAE
Launch TRAE IDE on your computer.

### Step 2 — Open the Project Folder
- Go to **File → Open Folder**
- Select the `habit_tracker` folder

### Step 3 — Open Terminal in TRAE
- Press `` Ctrl+` `` (backtick) or go to **View → Terminal**

### Step 4 — Install Dependencies

```bash
pip install matplotlib
```

That's it! Python + Tkinter are built-in with Python.

### Step 5 — Run the Desktop App (Python)

```bash
cd python_app
python main.py
```

### Step 6 — Run the Web App

Option A — Just open the file:
- Right-click `index.html` → **Open with Live Server**
- Or double-click `index.html` to open in your browser

Option B — Using TRAE's Live Server:
- Install "Live Server" extension in TRAE
- Right-click `index.html` → **Open with Live Server**

---

## 🐍 Python App — How to Use

```
1. Run: python main.py
2. Enter your name → Click "Start Blooming"
3. You'll see 4 default habits already added
4. Click "Mark Done" to tick off a habit
5. Go to "📊 Progress" to see your charts
6. Go to "💖 Journal" to write gratitude entries
7. Click "📥 Export to CSV" to save your data
```

---

## 🌐 Web App — How to Use

```
1. Open index.html in Chrome/Firefox
2. Enter your name → Press Enter or click button
3. Navigate using the sidebar (desktop) or bottom bar (mobile)
4. Add habits with "+ Add Habit" button
5. Check off habits from "My Day" tab
6. View charts in "Progress" tab
7. Write journal entries in "Journal" tab
```

---

## 📚 Unit Coverage Map

| Unit | Topic | Where in Code |
|------|-------|---------------|
| Unit 1 | Introduction to Python | `main.py` — variables, control flow, entry point |
| Unit 2 | Collections & Functions | `main.py` — lists, dicts, list comprehensions, lambda |
| Unit 3 | File & Exception Handling | `utils/file_manager.py` — CSV export/import, try/except |
| Unit 4 | GUI + Data Connectivity | `main.py` — all Tkinter views, `db/database.py` — SQLite |
| Unit 5 | Classes & OOP | `models/habit.py`, `BaseView`, `BloomApp`, `DatabaseManager` |
| Unit 6 | Data Analysis & Visualization | `ProgressView` — matplotlib bar chart + pie chart |

---

## ✅ Features Checklist

- [x] User Login (enter name)
- [x] Add habits with emoji & color
- [x] Mark habits complete/incomplete
- [x] Data saved to SQLite database
- [x] Weekly bar chart (matplotlib)
- [x] Habit completion pie chart
- [x] 30-day monthly summary
- [x] Streak tracking
- [x] Gratitude & Wins journal
- [x] CSV export (file handling)
- [x] Exception handling throughout
- [x] OOP: 5+ classes used
- [x] Responsive web version
- [x] Soft-girl pastel theme

---

## 🛠 Troubleshooting

**"No module named matplotlib"**
```bash
pip install matplotlib
```

**"No module named tkinter"**
```bash
# Linux:
sudo apt-get install python3-tk
# Mac: reinstall Python from python.org
```

**Web app not loading styles:**
- Make sure `style.css` and `app.js` are in the SAME folder as `index.html`
- Open via a browser, not via file path in some cases — use Live Server

---

## 📝 Viva/Presentation Notes

**Q: Which units does this project cover?**
A: All 6 units — Python basics (U1), Collections (U2), File handling with CSV export and exception handling (U3), Tkinter GUI + SQLite (U4), OOP with 5+ classes (U5), Matplotlib charts (U6).

**Q: What is the data flow?**
A: User enters name → stored in SQLite users table → habits added to habits table → completion logged in habit_logs table → matplotlib reads logs and generates charts → CSV export via FileManager class.

**Q: What is the architecture?**
A: MVC pattern — Models (habit.py), Views (Tkinter Frame subclasses), Controller (BloomApp class).

---

*Made with 🌸 — Bloom Daily Habit Tracker*
