// ═══════════════════════════════════════════
//  BLOOM — Daily Habit Tracker
//  app.js  |  All app logic
// ═══════════════════════════════════════════

// ── STATE ──────────────────────────────────
const STATE = {
  user: null,
  habits: [],
  logs: {},       // { "YYYY-MM-DD": { habitId: true/false } }
  journal: [],    // [ { date, gratitude, wins } ]
  selectedEmoji: '🌸',
  selectedColor: '#f4a9a8',
};

const QUOTES = [
  "Believe in yourself and you will be unstoppable.",
  "Small steps every day lead to big changes.",
  "You are doing better than you think. 🌸",
  "Progress, not perfection.",
  "Today is a new chance to bloom. 🌷",
  "Consistency is the magic ingredient.",
  "Your habits shape your future. Keep going! ✨",
  "One good habit at a time.",
  "Self-care is not selfish — it's necessary. 💖",
  "Every day you grow a little more. 🌱",
];

const EMOJIS = ['🌸','💧','📖','🧘','🏃','🥗','😴','🌿','💪','✍️','🎯','☀️','🎵','🍎','🧠'];
const COLORS = ['#f4a9a8','#d4a5c9','#a8dcd1','#c9bfe8','#ffd6a5','#fdcfe8','#b5ead7','#c7ceea','#ffc8dd','#a2d2ff'];

// ── UTILS ──────────────────────────────────
function today() {
  return new Date().toISOString().slice(0, 10);
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function uid() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
}

function save() {
  localStorage.setItem('bloom_state', JSON.stringify({
    user: STATE.user,
    habits: STATE.habits,
    logs: STATE.logs,
    journal: STATE.journal,
  }));
}

function load() {
  try {
    const raw = localStorage.getItem('bloom_state');
    if (!raw) return;
    const d = JSON.parse(raw);
    STATE.user    = d.user    || null;
    STATE.habits  = d.habits  || [];
    STATE.logs    = d.logs    || {};
    STATE.journal = d.journal || [];
  } catch(e) { /* fresh start */ }
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2200);
}

// ── LOGIN / LOGOUT ─────────────────────────
function login() {
  const name = document.getElementById('username-input').value.trim();
  if (!name) { showToast('Please enter your name 🌸'); return; }
  STATE.user = name;
  save();
  document.getElementById('login-screen').classList.remove('active');
  document.getElementById('app-screen').classList.add('active');
  initApp();
}

function logout() {
  document.getElementById('app-screen').classList.remove('active');
  document.getElementById('login-screen').classList.add('active');
  document.getElementById('username-input').value = '';
}

// ── APP INIT ───────────────────────────────
function initApp() {
  // Seed defaults if first run
  if (STATE.habits.length === 0) {
    const defaults = [
      { id: uid(), name: 'Drink 3L Water',   emoji: '💧', color: '#a8dcd1' },
      { id: uid(), name: '30 mins Exercise', emoji: '🏃', color: '#f4a9a8' },
      { id: uid(), name: 'Read 10 Pages',    emoji: '📖', color: '#d4a5c9' },
      { id: uid(), name: 'Meditation',       emoji: '🧘', color: '#c9bfe8' },
    ];
    STATE.habits = defaults;
    save();
  }

  document.getElementById('nav-user').textContent = '👤 ' + STATE.user;
  updateDashboard();
  renderHabits();
  renderProgress();
  renderJournal();
}

// ── GREETING ───────────────────────────────
function getGreeting() {
  const h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 17) return 'Good afternoon';
  return 'Good evening';
}

// ── TAB SWITCHING ─────────────────────────
function switchTab(name, el) {
  // Deactivate all tabs
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.querySelectorAll('[data-bnav]').forEach(n => n.classList.remove('active'));

  document.getElementById('tab-' + name).classList.add('active');
  if (el) el.classList.add('active');

  if (name === 'dashboard') updateDashboard();
  if (name === 'progress')  renderProgress();
  if (name === 'journal')   renderJournal();
}

// ═══════════════════════════
//  DASHBOARD
// ═══════════════════════════
function updateDashboard() {
  const dt = today();

  // Greeting & date
  document.getElementById('dashboard-greeting').textContent =
    getGreeting() + ', ' + STATE.user + '! ' + ['🌤','🌸','✨','🌷'][new Date().getDay() % 4];
  document.getElementById('dashboard-date').textContent =
    new Date().toLocaleDateString('en-IN', { weekday:'long', day:'numeric', month:'long', year:'numeric' });

  // Random quote
  document.getElementById('quote-text').textContent =
    QUOTES[new Date().getDate() % QUOTES.length];

  // Today's log
  const log = STATE.logs[dt] || {};
  const done = STATE.habits.filter(h => log[h.id]).length;
  const total = STATE.habits.length;
  const pct = total > 0 ? Math.round((done / total) * 100) : 0;

  // Ring
  const circle = document.getElementById('ring-circle');
  const circ = 150.8;
  circle.style.strokeDashoffset = circ - (circ * pct / 100);
  document.getElementById('ring-pct').textContent = pct + '%';

  // Habit list
  const list = document.getElementById('today-habits-list');
  list.innerHTML = '';
  if (STATE.habits.length === 0) {
    list.innerHTML = '<p style="color:var(--text-soft);font-size:.88rem;padding:.5rem 0">No habits yet — add some in the Habits tab! 🌱</p>';
  } else {
    STATE.habits.forEach((h, i) => {
      const completed = !!log[h.id];
      const row = document.createElement('div');
      row.className = 'habit-row' + (completed ? ' completed' : '');
      row.style.animationDelay = (i * 0.07) + 's';
      row.innerHTML = `
        <div class="habit-check ${completed ? 'done' : ''}">✓</div>
        <span class="habit-emoji">${h.emoji}</span>
        <span class="habit-name">${h.name}</span>
        <span class="habit-streak">🔥 ${getStreak(h.id)}d</span>
      `;
      row.onclick = () => toggleHabit(h.id, row);
      list.appendChild(row);
    });
  }

  // Stats
  document.getElementById('stat-today').textContent = done;
  document.getElementById('stat-total').textContent = total;
  document.getElementById('stat-streak').textContent = getOverallStreak();
  document.getElementById('stat-week').textContent = getWeekPct() + '%';
}

function toggleHabit(id, row) {
  const dt = today();
  if (!STATE.logs[dt]) STATE.logs[dt] = {};
  STATE.logs[dt][id] = !STATE.logs[dt][id];
  save();
  updateDashboard();
  renderHabits();
  showToast(STATE.logs[dt][id] ? '✅ Habit completed!' : '↩️ Habit unchecked');
}

function getStreak(habitId) {
  let streak = 0;
  let d = new Date();
  while (true) {
    const key = d.toISOString().slice(0, 10);
    if (STATE.logs[key] && STATE.logs[key][habitId]) {
      streak++;
      d.setDate(d.getDate() - 1);
    } else break;
  }
  return streak;
}

function getOverallStreak() {
  let streak = 0;
  let d = new Date();
  while (true) {
    const key = d.toISOString().slice(0, 10);
    const log = STATE.logs[key] || {};
    const anyDone = STATE.habits.some(h => log[h.id]);
    if (anyDone) { streak++; d.setDate(d.getDate() - 1); }
    else break;
  }
  return streak;
}

function getWeekPct() {
  if (STATE.habits.length === 0) return 0;
  let total = 0, done = 0;
  for (let i = 0; i < 7; i++) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    const key = d.toISOString().slice(0, 10);
    const log = STATE.logs[key] || {};
    total += STATE.habits.length;
    done  += STATE.habits.filter(h => log[h.id]).length;
  }
  return total > 0 ? Math.round((done / total) * 100) : 0;
}

// ═══════════════════════════
//  HABITS TAB
// ═══════════════════════════
function renderHabits() {
  const grid = document.getElementById('habits-grid');
  const empty = document.getElementById('empty-habits');
  grid.innerHTML = '';

  if (STATE.habits.length === 0) {
    empty.style.display = 'block';
    return;
  }
  empty.style.display = 'none';

  const dt = today();
  const log = STATE.logs[dt] || {};

  STATE.habits.forEach((h, i) => {
    const done = !!log[h.id];
    const streak = getStreak(h.id);
    const card = document.createElement('div');
    card.className = 'habit-card';
    card.style.animationDelay = (i * 0.06) + 's';
    card.innerHTML = `
      <div class="habit-card-color-bar" style="background:${h.color}"></div>
      <div class="habit-card-top">
        <span class="habit-card-emoji">${h.emoji}</span>
        <span class="habit-card-title">${h.name}</span>
      </div>
      <div class="habit-card-streak">🔥 ${streak} day streak</div>
      <div class="habit-card-actions">
        <button class="habit-action-btn btn-complete ${done ? 'done' : ''}"
          onclick="toggleHabitCard('${h.id}',this)">
          ${done ? '✅ Done!' : '◯ Mark Done'}
        </button>
        <button class="habit-action-btn btn-delete" onclick="deleteHabit('${h.id}',event)">🗑</button>
      </div>
    `;
    grid.appendChild(card);
  });
}

function toggleHabitCard(id, btn) {
  const dt = today();
  if (!STATE.logs[dt]) STATE.logs[dt] = {};
  STATE.logs[dt][id] = !STATE.logs[dt][id];
  const done = STATE.logs[dt][id];
  btn.textContent = done ? '✅ Done!' : '◯ Mark Done';
  btn.classList.toggle('done', done);
  save();
  updateDashboard();
  showToast(done ? '🌸 Great job!' : '↩️ Unchecked');
}

function deleteHabit(id, e) {
  e.stopPropagation();
  if (!confirm('Delete this habit?')) return;
  STATE.habits = STATE.habits.filter(h => h.id !== id);
  save();
  renderHabits();
  updateDashboard();
  showToast('🗑 Habit removed');
}

// ── ADD HABIT MODAL ────────────────────────
function openAddHabit() {
  buildEmojiPicker();
  buildColorPicker();
  document.getElementById('habit-name-input').value = '';
  document.getElementById('modal-overlay').classList.add('open');
}

function closeAddHabit() {
  document.getElementById('modal-overlay').classList.remove('open');
}

function closeModal(e) {
  if (e.target === document.getElementById('modal-overlay')) closeAddHabit();
}

function buildEmojiPicker() {
  const wrap = document.getElementById('emoji-picker');
  wrap.innerHTML = '';
  EMOJIS.forEach(em => {
    const btn = document.createElement('button');
    btn.className = 'ep-btn' + (em === STATE.selectedEmoji ? ' selected' : '');
    btn.textContent = em;
    btn.onclick = () => {
      STATE.selectedEmoji = em;
      wrap.querySelectorAll('.ep-btn').forEach(b => b.classList.remove('selected'));
      btn.classList.add('selected');
    };
    wrap.appendChild(btn);
  });
}

function buildColorPicker() {
  const wrap = document.getElementById('color-picker');
  wrap.innerHTML = '';
  COLORS.forEach(c => {
    const btn = document.createElement('button');
    btn.className = 'cp-btn' + (c === STATE.selectedColor ? ' selected' : '');
    btn.style.background = c;
    btn.onclick = () => {
      STATE.selectedColor = c;
      wrap.querySelectorAll('.cp-btn').forEach(b => b.classList.remove('selected'));
      btn.classList.add('selected');
    };
    wrap.appendChild(btn);
  });
}

function saveHabit() {
  const name = document.getElementById('habit-name-input').value.trim();
  if (!name) { showToast('Please enter a habit name 🌸'); return; }
  STATE.habits.push({
    id: uid(), name, emoji: STATE.selectedEmoji, color: STATE.selectedColor
  });
  save();
  closeAddHabit();
  renderHabits();
  updateDashboard();
  showToast('🌱 New habit added!');
}

// ═══════════════════════════
//  PROGRESS TAB
// ═══════════════════════════
function renderProgress() {
  renderWeeklyChart();
  renderCompletionBars();
  renderMonthlyLine();
  renderMonthlySummary();
}

function renderWeeklyChart() {
  const wrap = document.getElementById('weekly-chart');
  wrap.innerHTML = '';
  const days = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const today_dow = (new Date().getDay() + 6) % 7; // Mon=0

  for (let i = 6; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    const key = d.toISOString().slice(0, 10);
    const log = STATE.logs[key] || {};
    const total = STATE.habits.length;
    const done  = total > 0 ? STATE.habits.filter(h => log[h.id]).length : 0;
    const pct   = total > 0 ? Math.round((done / total) * 100) : 0;
    const dow   = (d.getDay() + 6) % 7;
    const isToday = i === 0;

    const col = document.createElement('div');
    col.className = 'bar-col' + (isToday ? ' bar-today' : '');
    col.innerHTML = `
      <div class="bar-fill" data-val="${pct}%" style="height:${pct}%; min-height:${pct>0?'8px':'4px'}"></div>
      <span class="bar-label">${days[dow]}</span>
    `;
    wrap.appendChild(col);
  }
}

function renderCompletionBars() {
  const wrap = document.getElementById('habit-completion-bars');
  wrap.innerHTML = '';
  const dt = today();
  const log = STATE.logs[dt] || {};

  if (STATE.habits.length === 0) {
    wrap.innerHTML = '<p style="color:var(--text-soft);font-size:.85rem">No habits to show yet.</p>';
    return;
  }

  STATE.habits.forEach(h => {
    const done = !!log[h.id];
    const row = document.createElement('div');
    row.className = 'completion-row';
    row.innerHTML = `
      <div class="completion-header">
        <span class="completion-name">${h.emoji} ${h.name}</span>
        <span class="completion-pct">${done ? '100%' : '0%'}</span>
      </div>
      <div class="completion-track">
        <div class="completion-fill" style="width:${done ? '100' : '0'}%;background:${h.color}"></div>
      </div>
    `;
    wrap.appendChild(row);
  });
}

function renderMonthlyLine() {
  const wrap = document.getElementById('monthly-chart');
  wrap.innerHTML = '';
  if (STATE.habits.length === 0) return;

  for (let i = 29; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    const key = d.toISOString().slice(0, 10);
    const log = STATE.logs[key] || {};
    const done = STATE.habits.filter(h => log[h.id]).length;
    const pct  = Math.round((done / STATE.habits.length) * 100);

    const dot = document.createElement('div');
    dot.className = 'line-dot';
    dot.innerHTML = `<div class="line-bar" style="height:${Math.max(pct,3)}%"></div>`;
    wrap.appendChild(dot);
  }
}

function renderMonthlySummary() {
  const wrap = document.getElementById('monthly-summary');
  wrap.innerHTML = '';
  const logs = STATE.logs;
  let totalDays = 0, perfDays = 0, totalCompleted = 0;

  for (let i = 29; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    const key = d.toISOString().slice(0, 10);
    const log = logs[key] || {};
    const done = STATE.habits.filter(h => log[h.id]).length;
    if (Object.keys(log).length > 0 || done > 0) totalDays++;
    if (done === STATE.habits.length && STATE.habits.length > 0) perfDays++;
    totalCompleted += done;
  }

  const items = [
    { emoji: '📅', val: totalDays,      label: 'Active Days' },
    { emoji: '🏆', val: perfDays,       label: 'Perfect Days' },
    { emoji: '✅', val: totalCompleted, label: 'Total Done' },
    { emoji: '🔥', val: getOverallStreak(), label: 'Best Streak' },
  ];

  items.forEach(it => {
    const el = document.createElement('div');
    el.className = 'summary-item';
    el.innerHTML = `<div class="s-emoji">${it.emoji}</div><div class="s-val">${it.val}</div><div class="s-label">${it.label}</div>`;
    wrap.appendChild(el);
  });
}

// ═══════════════════════════
//  JOURNAL TAB
// ═══════════════════════════
function saveJournal() {
  const gratitude = document.getElementById('gratitude-input').value.trim();
  const wins      = document.getElementById('wins-input').value.trim();
  if (!gratitude && !wins) { showToast('Please write something first 💖'); return; }

  const entry = { date: today(), gratitude, wins };
  // Replace existing entry for today
  const idx = STATE.journal.findIndex(j => j.date === today());
  if (idx >= 0) STATE.journal[idx] = entry;
  else STATE.journal.unshift(entry);

  save();
  document.getElementById('gratitude-input').value = '';
  document.getElementById('wins-input').value = '';
  renderJournal();
  showToast('💖 Journal saved!');
}

function renderJournal() {
  const wrap = document.getElementById('journal-entries');
  wrap.innerHTML = '';
  if (STATE.journal.length === 0) {
    wrap.innerHTML = '<p style="color:var(--text-soft);font-size:.88rem">No journal entries yet. Write your first one! ✨</p>';
    return;
  }
  STATE.journal.slice(0, 10).forEach(j => {
    const card = document.createElement('div');
    card.className = 'journal-entry-card';
    card.innerHTML = `
      <div class="je-date">📅 ${formatDate(j.date)}</div>
      ${j.gratitude ? `<div class="je-section"><div class="je-label">✨ Gratitude</div><div class="je-text">${j.gratitude}</div></div>` : ''}
      ${j.wins ? `<div class="je-section"><div class="je-label">🏆 Wins</div><div class="je-text">${j.wins}</div></div>` : ''}
    `;
    wrap.appendChild(card);
  });
}

// ═══════════════════════════
//  BOOTSTRAP
// ═══════════════════════════
document.addEventListener('DOMContentLoaded', () => {
  load();
  if (STATE.user) {
    document.getElementById('login-screen').classList.remove('active');
    document.getElementById('app-screen').classList.add('active');
    initApp();
  }

  // Enter key on login
  document.getElementById('username-input').addEventListener('keydown', e => {
    if (e.key === 'Enter') login();
  });

  // Enter key on habit name
  document.getElementById('habit-name-input').addEventListener('keydown', e => {
    if (e.key === 'Enter') saveHabit();
  });
});
