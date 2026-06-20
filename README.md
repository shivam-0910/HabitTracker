# Habit Tracker Pro

A modern desktop habit tracking application built with Python and PySide6.

Track habits, analyze progress, visualize performance trends, and securely back up your data — all in a clean desktop experience.

---

## Features

### 📊 Dashboard

- Daily habit overview
- Completion tracking
- Live statistics
- Streak monitoring
- Quick habit management

### ✅ Habit Management

- Create habits
- Edit habits
- Delete habits
- Mark habits as complete
- Track daily progress

### 📈 Analytics

- Completion rate analysis
- Habit comparison charts
- Performance insights
- Historical tracking
- Completion heatmaps
- Trend visualization

### 🔐 Backup & Sync

- Export habit data
- Import backups
- Merge imported data
- Password-protected backups
- Encrypted backup files

### 🎨 Modern UI

- Built with PySide6
- Responsive layouts
- Custom dark theme
- Smooth desktop experience

---

## Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Analytics

![Analytics Overview](screenshots/analytics_overview.png)

![Analytics Charts](screenshots/analytics_charts.png)

### Backup & Sync

![Backup](screenshots/backup_sync.png)

---

## Technology Stack

| Component | Technology |
|------------|------------|
| Language | Python |
| GUI | PySide6 |
| Database | SQLite |
| Charts | Matplotlib |
| Packaging | PyInstaller |

---

## Installation

Clone the repository:

```bash
git clone https://github.com/shivam-0910/HabitTracker.git
cd HabitTracker
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run:

```bash
python main.py
```

---

## Build Executable

Build using the provided script:

```bat
build.bat
```

Or manually:

```bash
pyinstaller habit_tracker.spec
```

The executable will be generated in:

```text
dist/HabitTracker.exe
```

---

## Download

Pre-built executables are available from the Releases section.

Download the latest release:

https://github.com/shivam-0910/HabitTracker/releases

---

## Project Structure

```text
HabitTracker/
│
├── config/
├── data/
├── database/
├── logic/
├── models/
├── sync/
├── tests/
├── ui/
├── utils/
│
├── main.py
├── build.bat
├── habit_tracker.spec
├── requirements.txt
└── README.md
```

---

## Future Plans

- Cloud synchronization
- Multi-device support
- Mobile companion app
- Habit reminders
- Achievement system
- Data export formats
- Advanced analytics

---

## Author

Shivam

GitHub:
https://github.com/shivam-0910

---

## License

MIT License
