"""
Habit Card Widget - Interactive card for each habit
Now with compact row layout
"""
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, 
    QCheckBox, QPushButton, QProgressBar, QWidget
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont

from models.habit import Habit
from logic.completion_manager import CompletionManager
from logic.streak_calculator import StreakCalculator
from ui.widgets.time_input import TimeInputWidget
from utils.date_utils import today
from config.settings import HABIT_TYPES


class HabitCard(QFrame):
    """Interactive card widget for displaying and tracking a habit"""
    
    habit_updated = Signal()  # Emitted when habit is checked/unchecked
    
    def __init__(self, habit: Habit, completion_mgr: CompletionManager, 
                 streak_calc: StreakCalculator):
        super().__init__()
        self.habit = habit
        self.completion_mgr = completion_mgr
        self.streak_calc = streak_calc
        
        self.setObjectName("habit_card")
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Setup card UI in full-width row layout"""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(40, 20, 40, 20)
        main_layout.setSpacing(20)
        
        # Column 1: Color indicator + Habit name and description
        left_section = QHBoxLayout()
        left_section.setSpacing(15)
        
        # Color bar
        color_bar = QFrame()
        color_bar.setFixedWidth(4)
        color_bar.setFixedHeight(50)
        color_bar.setStyleSheet(f"background-color: {self.habit.color}; border-radius: 2px;")
        left_section.addWidget(color_bar)
        
        # Name and description
        name_layout = QVBoxLayout()
        name_layout.setSpacing(3)
        
        name_label = QLabel(self.habit.name)
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        name_label.setFont(font)
        name_layout.addWidget(name_label)
        
        if self.habit.description:
            desc_label = QLabel(self.habit.description)
            desc_label.setObjectName("muted")
            desc_label.setWordWrap(False)
            name_layout.addWidget(desc_label)
        
        left_section.addLayout(name_layout)
        
        # Set fixed width for left section to ensure alignment
        left_container = QWidget()
        left_container.setLayout(left_section)
        left_container.setFixedWidth(300)
        main_layout.addWidget(left_container)
        
        # Column 2: Completion input (checkbox OR time input + progress)
        if self.habit.is_checkbox():
            # Checkbox for checkbox-type habits
            self.checkbox = QCheckBox("Complete")
            font = QFont()
            font.setPointSize(15)
            self.checkbox.setFont(font)
            self.checkbox.setCursor(Qt.CursorShape.PointingHandCursor)
            self.checkbox.stateChanged.connect(self.on_checkbox_changed)
            main_layout.addWidget(self.checkbox)
        else:
            # Time input widget (timer + progress bar built-in)
            self.time_input = TimeInputWidget(self.habit.target_time)
            self.time_input.time_changed.connect(self.on_time_changed)
            main_layout.addWidget(self.time_input)
        
        main_layout.addStretch()
        
        # Column 3: Streak badge (right-aligned)
        self.streak_label = QLabel()
        self.streak_label.setObjectName("streak_label")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        self.streak_label.setFont(font)
        self.streak_label.setFixedWidth(150)
        self.streak_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        main_layout.addWidget(self.streak_label)
    
    def load_data(self):
        """Load current completion data"""
        # Get today's completion
        completion = self.completion_mgr.get_completion(self.habit.id, today())
        
        # Update checkbox/time input
        if self.habit.is_checkbox():
            is_completed = completion.completed if completion else False
            self.checkbox.setChecked(is_completed)
        else:
            # Load elapsed time in SECONDS
            time_spent_seconds = completion.time_spent if completion else 0
            self.time_input.set_elapsed_seconds(time_spent_seconds)
        
        # Update streak badge
        self._update_streak_badge()
    
    def _update_streak_badge(self):
        """Update streak display"""
        status = self.streak_calc.get_streak_status(self.habit)
        streak = status['current_streak']
        
        if streak > 0:
            self.streak_label.setText(f"🔥 {streak} day{'s' if streak != 1 else ''}")
        else:
            self.streak_label.setText("—")
    
    def _notify_completion(self):
        """Send notification for habit completion"""
        try:
            # Get main window and notification manager
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            
            for widget in app.topLevelWidgets():
                if hasattr(widget, 'notification_mgr'):
                    # Notify completion
                    widget.notification_mgr.notify_habit_completed(self.habit.name)
                    
                    # Check streak milestone
                    status = self.streak_calc.get_streak_status(self.habit)
                    if status['current_streak'] > 0:
                        widget.notification_mgr.notify_streak_milestone(
                            self.habit.name,
                            status['current_streak']
                        )
                    
                    # Check if all habits completed (perfect day)
                    self._check_perfect_day(widget.notification_mgr)
                    break
        except:
            pass  # Fail silently if notifications not available
    
    def _check_perfect_day(self, notification_mgr):
        """Check if all habits completed today"""
        from logic.habit_manager import HabitManager
        habit_mgr = HabitManager()
        
        all_habits = habit_mgr.get_all_habits()
        all_completed = all(
            self.completion_mgr.is_completed(h.id, today())
            for h in all_habits
        )
        
        if all_completed and len(all_habits) > 0:
            notification_mgr.notify_perfect_day()
    
    def on_checkbox_changed(self, state):
        """Handle checkbox state change"""
        is_completed = state == Qt.CheckState.Checked.value
        
        if is_completed:
            self.completion_mgr.mark_completed(self.habit.id, today())
            
            # Trigger notification
            self._notify_completion()
        else:
            self.completion_mgr.mark_incomplete(self.habit.id, today())
        
        # Update only this card's streak
        self._update_streak_badge()
        
        # Notify parent to refresh ONLY stats (not reload all habits)
        self.habit_updated.emit()
    
    def on_time_changed(self, elapsed_seconds):
        """
        Handle time change from timer widget
        elapsed_seconds is the total time in SECONDS
        """
        # Mark as completed if any time spent
        if elapsed_seconds > 0:
            self.completion_mgr.mark_completed(
                self.habit.id, 
                today(), 
                time_spent=elapsed_seconds  # Store SECONDS
            )
        else:
            self.completion_mgr.mark_incomplete(self.habit.id, today())
        
        # Update only this card's streak
        self._update_streak_badge()
        
        # Notify parent to refresh ONLY stats (not reload all habits)
        self.habit_updated.emit()