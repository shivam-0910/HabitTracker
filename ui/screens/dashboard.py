"""
Dashboard Screen - Today's habits in full-width view
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QFrame
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from datetime import datetime

from logic.habit_manager import HabitManager
from logic.completion_manager import CompletionManager
from logic.streak_calculator import StreakCalculator
from ui.widgets.habit_card import HabitCard
from ui.screens.add_habit_dialog import AddHabitDialog
from utils.date_utils import today


class DashboardScreen(QWidget):
    """Main dashboard showing today's habits in full view"""
    
    def __init__(self):
        super().__init__()
        self.habit_mgr = HabitManager()
        self.completion_mgr = CompletionManager()
        self.streak_calc = StreakCalculator()
        
        # Clock timer
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_label = None  # Will be set in setup_ui
        
        self.setup_ui()
        
        # Start clock updates
        self.clock_timer.start(1000)  # Update every second
    
    def setup_ui(self):
        """Setup the dashboard UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header section (full width)
        header = self._create_header()
        layout.addWidget(header)
        
        # Habits section (full width, no stats cards)
        habits_section = self._create_habits_section()
        layout.addLayout(habits_section, 1)  # Stretch factor
        
        # Load habits initially
        self._load_habits()
    
    def _create_header(self):
        """Create header with date, stats, and add button"""
        header = QFrame()
        header.setObjectName("header")
        header.setStyleSheet("""
            QFrame#header {
                background-color: #1A1A2E;
                border-bottom: 2px solid #FF6B9D;
            }
        """)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(40, 40, 40, 40)
        header_layout.setSpacing(25)
        
        # Top row: Greeting + Stats + Add Button
        top_row = QHBoxLayout()
        
        # Left side - Date and greeting
        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)
        
        # Greeting based on time
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good Morning! ☀️"
        elif hour < 18:
            greeting = "Good Afternoon! 🌤️"
        else:
            greeting = "Good Evening! 🌙"
        
        greeting_label = QLabel(greeting)
        greeting_label.setObjectName("title")
        greeting_font = QFont()
        greeting_font.setPointSize(24)
        greeting_font.setBold(True)
        greeting_label.setFont(greeting_font)
        left_layout.addWidget(greeting_label)
        
        # Today's date
        date_str = today().strftime("%A, %B %d, %Y")
        date_label = QLabel(date_str)
        date_label.setObjectName("subtitle")
        date_font = QFont()
        date_font.setPointSize(13)
        date_font.setItalic(True)
        date_label.setFont(date_font)
        date_label.setStyleSheet("color: #999;")
        left_layout.addWidget(date_label)
        
        # 24-hour clock
        self.clock_label = QLabel()
        self.update_clock()  # Set initial time
        clock_font = QFont()
        clock_font.setPointSize(16)
        clock_font.setBold(True)
        clock_font.setFamily("Courier")
        self.clock_label.setFont(clock_font)
        self.clock_label.setStyleSheet("color: #FF6B9D; letter-spacing: 2px;")
        left_layout.addWidget(self.clock_label)
        
        top_row.addLayout(left_layout)
        top_row.addStretch()
        
        # Center - Inline stats
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(30)
        
        self.stats_labels = {}
        stat_items = [
            ("total", "Total", "#FF4081"),
            ("completed", "Done", "#4CAF50"),
            ("streak", "Streaks", "#FF9800")
        ]
        
        for stat_id, label, color in stat_items:
            stat_widget = QWidget()
            stat_layout = QHBoxLayout(stat_widget)
            stat_layout.setContentsMargins(0, 0, 0, 0)
            stat_layout.setSpacing(10)
            
            value_label = QLabel("0")
            value_label.setObjectName("stat_number")
            value_label.setStyleSheet(f"color: {color}; font-size: 28px;")
            stat_layout.addWidget(value_label)
            
            name_label = QLabel(label)
            name_label.setObjectName("stat_label")
            stat_layout.addWidget(name_label)
            
            stats_layout.addWidget(stat_widget)
            self.stats_labels[stat_id] = value_label
        
        top_row.addLayout(stats_layout)
        top_row.addStretch()
        
        # Right side - Add habit button
        add_button = QPushButton("➕ Add Habit")
        add_button.setObjectName("primary_button")
        add_button.setCursor(Qt.CursorShape.PointingHandCursor)
        add_button.setMinimumHeight(45)
        add_button.setMinimumWidth(160)
        add_button.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 8px;
                background-color: #FF6B9D;
                color: white;
                border: none;
            }
            QPushButton:hover {
                background-color: #FF5290;
            }
        """)
        add_button.clicked.connect(self.add_habit)
        top_row.addWidget(add_button)
        
        header_layout.addLayout(top_row)
        
        return header
    
    def _create_habits_section(self):
        """Create full-width scrollable habits list"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Scroll area for habits
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                width: 8px;
                background-color: #1A1A2E;
            }
            QScrollBar::handle:vertical {
                background-color: #FF6B9D;
                border-radius: 4px;
            }
        """)
        
        # Container for habit cards
        self.habits_container = QWidget()
        self.habits_layout = QVBoxLayout(self.habits_container)
        self.habits_layout.setSpacing(0)  # No spacing for seamless rows
        self.habits_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.habits_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll.setWidget(self.habits_container)
        layout.addWidget(scroll)
        
        return layout
    
    def refresh(self):
        """Refresh dashboard data - ONLY update stats, not habits"""
        self._update_stats()
        # DON'T reload habits - they manage their own state
    
    def update_clock(self):
        """Update the 24-hour clock display"""
        if self.clock_label:
            current_time = datetime.now().strftime("%H:%M:%S")
            self.clock_label.setText(current_time)
    
    def _update_stats(self):
        """Update inline statistics"""
        habits = self.habit_mgr.get_all_habits()
        total_habits = len(habits)
        
        # Count completed today
        completed_today = 0
        active_streaks = 0
        
        for habit in habits:
            if self.completion_mgr.is_completed(habit.id, today()):
                completed_today += 1
            
            status = self.streak_calc.get_streak_status(habit)
            if status['current_streak'] > 0:
                active_streaks += 1
        
        # Update inline stat labels
        self.stats_labels['total'].setText(str(total_habits))
        self.stats_labels['completed'].setText(str(completed_today))
        self.stats_labels['streak'].setText(str(active_streaks))
    
    def _load_habits(self):
        """Load and display today's habits"""
        # Clear existing habit cards
        while self.habits_layout.count():
            item = self.habits_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Get all active habits
        habits = self.habit_mgr.get_all_habits()
        
        if not habits:
            # Show empty state
            empty_widget = QWidget()
            empty_layout = QVBoxLayout(empty_widget)
            empty_layout.setContentsMargins(40, 150, 40, 150)
            
            empty_label = QLabel("No habits yet! Click 'Add Habit' to get started. 🚀")
            empty_label.setObjectName("muted")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            font = empty_label.font()
            font.setPointSize(18)
            font.setItalic(True)
            empty_label.setFont(font)
            empty_label.setStyleSheet("color: #666; line-height: 1.6;")
            empty_layout.addWidget(empty_label)
            
            self.habits_layout.addWidget(empty_widget)
            return
        
        # Create habit card for each habit
        for i, habit in enumerate(habits):
            card = HabitCard(habit, self.completion_mgr, self.streak_calc)
            card.habit_updated.connect(self.refresh)
            
            # Better card styling with hover effects
            card.setStyleSheet(f"""
                QFrame#habit_card {{
                    background-color: #2A2A3E;
                    border-bottom: 1px solid #3A3A4E;
                    border-radius: 0px;
                }}
                QFrame#habit_card:hover {{
                    background-color: #323240;
                }}
            """)
            
            self.habits_layout.addWidget(card)
    
    def add_habit(self):
        """Show add habit dialog"""
        dialog = AddHabitDialog(self)
        if dialog.exec():
            # Refresh EVERYTHING after adding new habit
            self._load_habits()  # Reload habit list
            self._update_stats()  # Update stats