"""
All Habits Screen - Manage all habits
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QLineEdit, QComboBox, QMessageBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from logic.habit_manager import HabitManager
from logic.streak_calculator import StreakCalculator
from ui.screens.add_habit_dialog import AddHabitDialog
from ui.screens.edit_habit_dialog import EditHabitDialog
from config.settings import HABIT_TYPES


class AllHabitsScreen(QWidget):
    """Screen for managing all habits"""
    
    # Signal to notify when habits are updated
    habits_changed = Signal()
    
    def __init__(self):
        super().__init__()
        self.habit_mgr = HabitManager()
        self.streak_calc = StreakCalculator()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = self._create_header()
        layout.addWidget(header)
        
        # Filters
        filters = self._create_filters()
        layout.addWidget(filters)
        
        # Habits list
        habits_section = self._create_habits_section()
        layout.addLayout(habits_section, 1)
    
    def _create_header(self):
        """Create header with title and add button"""
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(40, 30, 40, 30)
        
        # Title
        title = QLabel("📋 All Habits")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        # Count label
        self.count_label = QLabel("0 habits")
        self.count_label.setObjectName("subtitle")
        header_layout.addWidget(self.count_label)
        
        header_layout.addStretch()
        
        # Add habit button
        add_btn = QPushButton("➕ Add Habit")
        add_btn.setObjectName("primary_button")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.add_habit)
        header_layout.addWidget(add_btn)
        
        return header
    
    def _create_filters(self):
        """Create filter bar"""
        filters_frame = QFrame()
        filters_frame.setStyleSheet("background-color: #2A2A3E; padding: 15px 40px;")
        filters_layout = QHBoxLayout(filters_frame)
        filters_layout.setSpacing(15)
        
        # Search box
        search_label = QLabel("Search:")
        filters_layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search habits...")
        self.search_input.setFixedWidth(300)
        self.search_input.textChanged.connect(self.apply_filters)
        filters_layout.addWidget(self.search_input)
        
        filters_layout.addSpacing(20)
        
        # Type filter
        type_label = QLabel("Type:")
        filters_layout.addWidget(type_label)
        
        self.type_filter = QComboBox()
        self.type_filter.addItem("All Types", None)
        self.type_filter.addItem("✓ Checkbox Only", HABIT_TYPES['CHECKBOX'])
        self.type_filter.addItem("⏱️ Time-Based Only", HABIT_TYPES['TIME_BASED'])
        self.type_filter.setFixedWidth(200)
        self.type_filter.currentIndexChanged.connect(self.apply_filters)
        filters_layout.addWidget(self.type_filter)
        
        filters_layout.addSpacing(20)
        
        # Sort by
        sort_label = QLabel("Sort by:")
        filters_layout.addWidget(sort_label)
        
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Name (A-Z)", "name")
        self.sort_combo.addItem("Created (Newest)", "created_new")
        self.sort_combo.addItem("Created (Oldest)", "created_old")
        self.sort_combo.addItem("Streak (Highest)", "streak")
        self.sort_combo.setFixedWidth(200)
        self.sort_combo.currentIndexChanged.connect(self.apply_filters)
        filters_layout.addWidget(self.sort_combo)
        
        filters_layout.addStretch()
        
        return filters_frame
    
    def _create_habits_section(self):
        """Create scrollable habits list"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        # Container
        self.habits_container = QWidget()
        self.habits_layout = QVBoxLayout(self.habits_container)
        self.habits_layout.setSpacing(0)
        self.habits_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.habits_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll.setWidget(self.habits_container)
        layout.addWidget(scroll)
        
        return layout
    
    def refresh(self):
        """Refresh habits list"""
        self.apply_filters()
    
    def apply_filters(self):
        """Apply search and filters"""
        # Clear existing
        while self.habits_layout.count():
            item = self.habits_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Get all habits
        all_habits = self.habit_mgr.get_all_habits()
        
        # Apply search filter
        search_term = self.search_input.text().lower()
        if search_term:
            all_habits = [h for h in all_habits 
                         if search_term in h.name.lower() or 
                         search_term in h.description.lower()]
        
        # Apply type filter
        type_filter = self.type_filter.currentData()
        if type_filter:
            all_habits = [h for h in all_habits if h.type == type_filter]
        
        # Apply sorting
        sort_by = self.sort_combo.currentData()
        if sort_by == "name":
            all_habits.sort(key=lambda h: h.name.lower())
        elif sort_by == "created_new":
            all_habits.sort(key=lambda h: h.created_at, reverse=True)
        elif sort_by == "created_old":
            all_habits.sort(key=lambda h: h.created_at)
        elif sort_by == "streak":
            all_habits.sort(
                key=lambda h: self.streak_calc.calculate_current_streak(h),
                reverse=True
            )
        
        # Update count
        self.count_label.setText(f"{len(all_habits)} habit{'s' if len(all_habits) != 1 else ''}")
        
        # Show habits
        if not all_habits:
            empty_label = QLabel("No habits found")
            empty_label.setObjectName("muted")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            font = empty_label.font()
            font.setPointSize(16)
            empty_label.setFont(font)
            self.habits_layout.addWidget(empty_label)
            return
        
        # Create habit rows
        for i, habit in enumerate(all_habits):
            row = self._create_habit_row(habit, i)
            self.habits_layout.addWidget(row)
    
    def _create_habit_row(self, habit, index):
        """Create a single habit row"""
        row = QFrame()
        row.setObjectName("habit_card")
        
        # Alternate colors
        if index % 2 == 0:
            row.setStyleSheet("background-color: #2A2A3E;")
        else:
            row.setStyleSheet("background-color: #252535;")
        
        layout = QHBoxLayout(row)
        layout.setContentsMargins(40, 20, 40, 20)
        layout.setSpacing(20)
        
        # Color indicator
        color_bar = QFrame()
        color_bar.setFixedWidth(4)
        color_bar.setFixedHeight(50)
        color_bar.setStyleSheet(f"background-color: {habit.color}; border-radius: 2px;")
        layout.addWidget(color_bar)
        
        # Name and type
        name_layout = QVBoxLayout()
        name_layout.setSpacing(3)
        
        name_label = QLabel(habit.name)
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        name_label.setFont(font)
        name_layout.addWidget(name_label)
        
        type_label = QLabel(f"{'✓ Checkbox' if habit.is_checkbox() else f'⏱️ Time-Based ({habit.target_time} min)'}")
        type_label.setObjectName("muted")
        name_layout.addWidget(type_label)
        
        name_container = QWidget()
        name_container.setLayout(name_layout)
        name_container.setFixedWidth(250)
        layout.addWidget(name_container)
        
        # Description
        if habit.description:
            desc_label = QLabel(habit.description)
            desc_label.setObjectName("muted")
            desc_label.setWordWrap(True)
            desc_label.setFixedWidth(300)
            layout.addWidget(desc_label)
        else:
            layout.addSpacing(300)
        
        # Stats
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(3)
        
        streak = self.streak_calc.calculate_current_streak(habit)
        streak_label = QLabel(f"🔥 {streak} day streak")
        streak_label.setObjectName("streak_label")
        stats_layout.addWidget(streak_label)
        
        rule_label = QLabel(f"Rule: {habit.streak_rule.capitalize()}")
        rule_label.setObjectName("muted")
        stats_layout.addWidget(rule_label)
        
        layout.addLayout(stats_layout)
        
        layout.addStretch()
        
        # Actions
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)
        
        # Edit button
        edit_btn = QPushButton("✏️ Edit")
        edit_btn.setObjectName("secondary_button")
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.clicked.connect(lambda: self.edit_habit(habit))
        actions_layout.addWidget(edit_btn)
        
        # Delete button
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.setObjectName("delete_button")
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.clicked.connect(lambda: self.delete_habit(habit))
        actions_layout.addWidget(delete_btn)
        
        layout.addLayout(actions_layout)
        
        return row
    
    def add_habit(self):
        """Show add habit dialog"""
        dialog = AddHabitDialog(self)
        if dialog.exec():
            self.refresh()
    
    def edit_habit(self, habit):
        """Show edit habit dialog"""
        dialog = EditHabitDialog(habit, self)
        if dialog.exec():
            self.refresh()
    
    def delete_habit(self, habit):
        """Delete a habit with confirmation"""
        reply = QMessageBox.question(
            self,
            "Delete Habit",
            f"Are you sure you want to delete '{habit.name}'?\n\nThis will also delete all completion history.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.habit_mgr.hard_delete_habit(habit.id)
            self.habits_changed.emit()  # Notify that habits have changed
            self.refresh()