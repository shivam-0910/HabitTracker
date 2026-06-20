"""
Notification Manager - Desktop notifications for habits
"""
from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import QTimer, QTime
import os

from logic.habit_manager import HabitManager
from logic.completion_manager import CompletionManager
from logic.streak_calculator import StreakCalculator
from utils.date_utils import today


class NotificationManager:
    """Manages desktop notifications and system tray"""
    
    def __init__(self, parent=None):
        self.parent = parent
        self.habit_mgr = HabitManager()
        self.completion_mgr = CompletionManager()
        self.streak_calc = StreakCalculator()
        
        # Create system tray icon
        self.tray_icon = QSystemTrayIcon(parent)
        self.setup_tray()
        
        # Daily reminder timer
        self.reminder_timer = QTimer()
        self.reminder_timer.timeout.connect(self.check_daily_reminder)
        self.reminder_timer.start(60000)  # Check every minute
        
        self.reminder_shown_today = False
    
    def setup_tray(self):
        """Setup system tray icon and menu"""
        # Try to load icon
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'app_icon.png')
        if os.path.exists(icon_path):
            icon = QIcon(icon_path)
        else:
            # Use default icon
            icon = QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_ComputerIcon)
        
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip("Habit Tracker")
        
        # Create menu
        menu = QMenu()
        
        # Show action
        show_action = QAction("Show Habit Tracker", menu)
        show_action.triggered.connect(self.show_main_window)
        menu.addAction(show_action)
        
        menu.addSeparator()
        
        # Quick stats action
        stats_action = QAction("Today's Progress", menu)
        stats_action.triggered.connect(self.show_daily_summary)
        menu.addAction(stats_action)
        
        menu.addSeparator()
        
        # Exit action
        exit_action = QAction("Exit", menu)
        exit_action.triggered.connect(QApplication.quit)
        menu.addAction(exit_action)
        
        self.tray_icon.setContextMenu(menu)
        
        # Click to show
        self.tray_icon.activated.connect(self.on_tray_activated)
        
        # Show tray
        self.tray_icon.show()
    
    def on_tray_activated(self, reason):
        """Handle tray icon click"""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:  # Left click
            self.show_main_window()
    
    def show_main_window(self):
        """Show main window"""
        if self.parent:
            self.parent.show()
            self.parent.activateWindow()
            self.parent.raise_()
    
    def check_daily_reminder(self):
        """Check if it's time for daily reminder"""
        current_time = QTime.currentTime()
        
        # Send reminder at 8:00 PM if not shown today
        if current_time.hour() == 20 and current_time.minute() == 0:
            if not self.reminder_shown_today:
                self.send_daily_reminder()
                self.reminder_shown_today = True
        
        # Reset flag at midnight
        if current_time.hour() == 0 and current_time.minute() == 0:
            self.reminder_shown_today = False
    
    def send_daily_reminder(self):
        """Send daily reminder notification"""
        habits = self.habit_mgr.get_all_habits()
        
        if not habits:
            return
        
        # Count incomplete habits
        incomplete = 0
        for habit in habits:
            if not self.completion_mgr.is_completed(habit.id, today()):
                incomplete += 1
        
        if incomplete > 0:
            title = "🔔 Daily Reminder"
            message = f"You have {incomplete} habit{'s' if incomplete != 1 else ''} to complete today!"
            self.show_notification(title, message)
    
    def show_daily_summary(self):
        """Show today's progress summary"""
        habits = self.habit_mgr.get_all_habits()
        
        if not habits:
            self.show_notification("No Habits", "You haven't created any habits yet.")
            return
        
        completed = 0
        active_streaks = 0
        
        for habit in habits:
            if self.completion_mgr.is_completed(habit.id, today()):
                completed += 1
            
            status = self.streak_calc.get_streak_status(habit)
            if status['current_streak'] > 0:
                active_streaks += 1
        
        total = len(habits)
        rate = int((completed / total) * 100) if total > 0 else 0
        
        title = "📊 Today's Progress"
        message = f"Completed: {completed}/{total} ({rate}%)\n"
        message += f"Active Streaks: {active_streaks} 🔥"
        
        self.show_notification(title, message)
    
    def notify_habit_completed(self, habit_name):
        """Notify when habit is completed"""
        title = "✅ Habit Completed!"
        message = f"Great job completing '{habit_name}'!"
        self.show_notification(title, message)
    
    def notify_streak_milestone(self, habit_name, streak):
        """Notify streak milestone"""
        milestones = [7, 14, 21, 30, 60, 90, 100, 365]
        
        if streak in milestones:
            title = "🔥 Streak Milestone!"
            message = f"Amazing! {streak} day streak on '{habit_name}'!"
            self.show_notification(title, message, duration=5000)
    
    def notify_perfect_day(self):
        """Notify when all habits completed"""
        title = "🎉 Perfect Day!"
        message = "You've completed all your habits today! Keep it up!"
        self.show_notification(title, message, duration=5000)
    
    def show_notification(self, title, message, duration=3000):
        """Show desktop notification"""
        if self.tray_icon.supportsMessages():
            self.tray_icon.showMessage(
                title,
                message,
                QSystemTrayIcon.MessageIcon.Information,
                duration
            )
    
    def hide_tray(self):
        """Hide system tray icon"""
        self.tray_icon.hide()
    
    def show_tray(self):
        """Show system tray icon"""
        self.tray_icon.show()