"""
Habit Tracker - Main Application Entry Point
"""
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from database.db_manager import DatabaseManager
from ui.main_window import MainWindow
from config.settings import BASE_DIR
from utils.notifications import NotificationManager


def load_stylesheet():
    """Load the vibrant theme stylesheet"""
    qss_path = Path(BASE_DIR) / 'ui' / 'styles' / 'vibrant_theme.qss'
    
    if qss_path.exists():
        with open(qss_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        print(f"⚠️ Warning: Stylesheet not found at {qss_path}")
        return ""


def main():
    """Main application entry point"""
    
    print("🚀 Starting Habit Tracker...")
    
    # Initialize database
    print("📊 Initializing database...")
    db = DatabaseManager()
    db.initialize()
    
    # Create Qt application
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Habit Tracker Pro")
    app.setOrganizationName("HabitTracker")
    app.setApplicationVersion("1.0.0")
    
    # Enable high DPI scaling
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)
    
    # Load and apply stylesheet
    print("🎨 Loading vibrant theme...")
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)
    
    # Create and show main window
    print("🪟 Creating main window...")
    window = MainWindow()
    
    # Setup notifications
    print("🔔 Setting up notifications...")
    notification_mgr = NotificationManager(window)
    window.notification_mgr = notification_mgr  # Attach to window
    
    window.show()
    
    print("✨ Habit Tracker is ready!")
    print("=" * 60)
    
    # Run application
    sys.exit(app.exec())


if __name__ == '__main__':
    main()