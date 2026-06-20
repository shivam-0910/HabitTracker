"""
Calendar Heatmap Widget - GitHub-style contribution calendar
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QFont, QPainter, QColor, QPen
from datetime import date, timedelta

from logic.completion_manager import CompletionManager
from utils.date_utils import today, days_ago


class CalendarHeatmap(QWidget):
    """GitHub-style calendar heatmap showing habit completions"""
    
    day_clicked = Signal(date)  # Emitted when day is clicked
    
    def __init__(self, habit_id=None, days=90):
        super().__init__()
        self.habit_id = habit_id
        self.days = days
        self.completion_mgr = CompletionManager()
        self.completion_data = {}  # date -> completion_rate
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup heatmap UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Title
        title_layout = QHBoxLayout()
        self.title_label = QLabel("Activity Calendar")
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.title_label.setFont(font)
        title_layout.addWidget(self.title_label)
        
        title_layout.addStretch()
        
        # Legend
        legend = self._create_legend()
        title_layout.addWidget(legend)
        
        layout.addLayout(title_layout)
        
        # Calendar grid
        self.calendar_frame = QFrame()
        self.calendar_layout = QGridLayout(self.calendar_frame)
        self.calendar_layout.setSpacing(3)
        self.calendar_layout.setContentsMargins(0, 0, 0, 0)
        
        layout.addWidget(self.calendar_frame)
    
    def _create_legend(self):
        """Create color legend"""
        legend = QFrame()
        layout = QHBoxLayout(legend)
        layout.setSpacing(5)
        layout.setContentsMargins(0, 0, 0, 0)
        
        layout.addWidget(QLabel("Less"))
        
        # Color boxes
        colors = ['#2A2A3E', '#4A5568', '#68D391', '#48BB78', '#38A169']
        for color in colors:
            box = QFrame()
            box.setFixedSize(15, 15)
            box.setStyleSheet(f"background-color: {color}; border-radius: 3px;")
            layout.addWidget(box)
        
        layout.addWidget(QLabel("More"))
        
        return legend
    
    def set_habit(self, habit_id):
        """Set habit to display"""
        self.habit_id = habit_id
        self.load_data()
    
    def load_data(self):
        """Load completion data and render calendar"""
        if not self.habit_id:
            return
        
        # Clear existing
        while self.calendar_layout.count():
            item = self.calendar_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Get date range
        end_date = today()
        start_date = days_ago(self.days - 1)
        
        # Get completions
        completions = self.completion_mgr.get_completions_for_period(
            self.habit_id, start_date, end_date
        )
        
        # Build completion map
        self.completion_data = {}
        for comp in completions:
            self.completion_data[comp.date] = 1 if comp.completed else 0
        
        # Render calendar grid
        self._render_calendar(start_date, end_date)
    
    def _render_calendar(self, start_date, end_date):
        """Render the calendar grid"""
        current_date = start_date
        
        # Calculate weeks
        week = 0
        row = 0
        
        # Add month labels
        month_labels = []
        current_month = None
        
        while current_date <= end_date:
            # Check if new month
            if current_date.month != current_month:
                current_month = current_date.month
                month_label = QLabel(current_date.strftime('%b'))
                month_label.setObjectName("muted")
                self.calendar_layout.addWidget(month_label, 0, week, 1, 4)
            
            # Get day of week (0=Monday, 6=Sunday)
            weekday = current_date.weekday()
            
            # Create day box
            day_box = self._create_day_box(current_date)
            self.calendar_layout.addWidget(day_box, weekday + 1, week)
            
            # Move to next day
            if weekday == 6:  # Sunday, move to next week
                week += 1
                row = 0
            
            current_date += timedelta(days=1)
    
    def _create_day_box(self, check_date):
        """Create a single day box"""
        box = QFrame()
        box.setFixedSize(15, 15)
        box.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Get completion status
        completed = self.completion_data.get(check_date, 0)
        
        # Color based on completion
        if completed:
            color = '#38A169'  # Green for completed
        elif check_date > today():
            color = '#1E1E2E'  # Future dates (darker)
        else:
            color = '#2A2A3E'  # Not completed
        
        box.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 3px;
            }}
            QFrame:hover {{
                border: 1px solid #FF4081;
            }}
        """)
        
        # Store date for tooltip and click
        box.date = check_date
        box.completed = completed
        
        # Tooltip
        tooltip = check_date.strftime('%A, %B %d, %Y')
        if completed:
            tooltip += "\n✓ Completed"
        elif check_date > today():
            tooltip += "\n(Future)"
        else:
            tooltip += "\n✗ Not completed"
        box.setToolTip(tooltip)
        
        # Click handler
        box.mousePressEvent = lambda e: self.day_clicked.emit(check_date)
        
        return box


class AllHabitsHeatmap(QWidget):
    """Heatmap showing all habits combined"""
    
    def __init__(self, days=90):
        super().__init__()
        self.days = days
        self.completion_mgr = CompletionManager()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 10)
        
        # Title
        title_layout = QHBoxLayout()
        title = QLabel("All Habits Activity")
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        title.setFont(font)
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        
        # Legend
        legend_layout = QHBoxLayout()
        legend_layout.addWidget(QLabel("Less"))
        
        colors = ['#2A2A3E', '#4A5568', '#68D391', '#48BB78', '#38A169']
        for color in colors:
            box = QFrame()
            box.setFixedSize(15, 15)
            box.setStyleSheet(f"background-color: {color}; border-radius: 3px;")
            legend_layout.addWidget(box)
        
        legend_layout.addWidget(QLabel("More"))
        title_layout.addLayout(legend_layout)
        
        layout.addLayout(title_layout)
        
        # Calendar
        self.calendar_frame = QFrame()
        self.calendar_layout = QGridLayout(self.calendar_frame)
        self.calendar_layout.setSpacing(2)
        self.calendar_layout.setContentsMargins(10, 10, 10, 10)
        
        layout.addWidget(self.calendar_frame)
        layout.addStretch()
    
    def load_data(self, habits):
        """Load data for all habits"""
        # Clear existing
        while self.calendar_layout.count():
            item = self.calendar_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if not habits:
            return
        
        # Get date range
        end_date = today()
        start_date = days_ago(self.days - 1)
        
        # Calculate completion rates per day
        completion_rates = {}  # date -> rate (0-1)
        
        current_date = start_date
        while current_date <= end_date:
            completed = 0
            total = len(habits)
            
            for habit in habits:
                if self.completion_mgr.is_completed(habit.id, current_date):
                    completed += 1
            
            rate = completed / total if total > 0 else 0
            completion_rates[current_date] = rate
            
            current_date += timedelta(days=1)
        
        # Render calendar
        self._render_calendar(start_date, end_date, completion_rates)
    
    def _render_calendar(self, start_date, end_date, rates):
        """Render calendar with completion rates"""
        current_date = start_date
        week = 0
        
        # Month labels
        current_month = None
        
        while current_date <= end_date:
            # Month label
            if current_date.month != current_month:
                current_month = current_date.month
                month_label = QLabel(current_date.strftime('%b'))
                month_label.setObjectName("muted")
                self.calendar_layout.addWidget(month_label, 0, week, 1, 4)
            
            weekday = current_date.weekday()
            
            # Create day box
            rate = rates.get(current_date, 0)
            day_box = self._create_day_box(current_date, rate)
            self.calendar_layout.addWidget(day_box, weekday + 1, week)
            
            if weekday == 6:
                week += 1
            
            current_date += timedelta(days=1)
    
    def _create_day_box(self, check_date, rate):
        """Create day box with color based on rate"""
        box = QFrame()
        box.setFixedSize(20, 20)
        
        # Color based on completion rate
        if check_date > today():
            color = '#1E1E2E'  # Future
        elif rate == 0:
            color = '#2A2A3E'  # None
        elif rate < 0.3:
            color = '#4A5568'  # Low
        elif rate < 0.6:
            color = '#68D391'  # Medium
        elif rate < 0.9:
            color = '#48BB78'  # High
        else:
            color = '#38A169'  # Perfect
        
        box.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 2px;
                border: 1px solid #1E1E2E;
            }}
            QFrame:hover {{
                border: 1px solid #FF4081;
            }}
        """)
        
        # Tooltip
        percentage = int(rate * 100)
        tooltip = check_date.strftime('%a %b %d')
        tooltip += f"\n{percentage}% completed"
        box.setToolTip(tooltip)
        
        return box