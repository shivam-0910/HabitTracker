from ui.widgets.calendar_heatmap import AllHabitsHeatmap
from ui.widgets.charts import CompletionLineChart, HabitComparisonBar
"""
Analytics Screen - Charts and statistics
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QComboBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from datetime import date, timedelta

from logic.habit_manager import HabitManager
from logic.completion_manager import CompletionManager
from logic.streak_calculator import StreakCalculator
from utils.date_utils import today, days_ago, get_last_n_days


class ScrollArea(QScrollArea):
    """Custom scroll area that properly handles mousewheel scrolling"""
    
    def wheelEvent(self, event):
        """Handle mousewheel scrolling"""
        # Get the vertical scrollbar
        scrollbar = self.verticalScrollBar()
        
        # Scroll by a reasonable amount (e.g., 3 steps)
        steps = event.angleDelta().y() // 120
        current_value = scrollbar.value()
        scrollbar.setValue(current_value - (steps * 40))
        
        event.accept()


class AnalyticsScreen(QWidget):
    """Screen for viewing analytics"""
    
    def __init__(self):
        super().__init__()
        self.habit_mgr = HabitManager()
        self.completion_mgr = CompletionManager()
        self.streak_calc = StreakCalculator()
        self.setup_ui()
        # Load initial data
        self.refresh()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = self._create_header()
        layout.addWidget(header)
        
        # Scroll area for stats
        self.scroll = ScrollArea()  # Custom scroll area for better wheel handling
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea {
                background-color: #15151E;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #1E1E2E;
                width: 12px;
                border: none;
            }
            QScrollBar::handle:vertical {
                background-color: #FF4081;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #FF1493;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        
        content = QWidget()
        content.setStyleSheet("background-color: #15151E;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 20, 20, 30)
        content_layout.setSpacing(20)
        
        # Overview stats
        overview = self._create_overview_section()
        content_layout.addWidget(overview)
        
        # Per-habit stats
        habit_stats = self._create_habit_stats_section()
        content_layout.addWidget(habit_stats)
        
        # Calendar heatmap
        heatmap_section = self._create_heatmap_section()
        content_layout.addWidget(heatmap_section)
        
        # Charts
        charts_section = self._create_charts_section()
        content_layout.addWidget(charts_section)
        
        # Weekly overview
        weekly = self._create_weekly_overview()
        content_layout.addWidget(weekly)
        
        content_layout.addStretch()
        
        self.scroll.setWidget(content)
        layout.addWidget(self.scroll)
    
    def _create_header(self):
        """Create header"""
        header = QFrame()
        header.setObjectName("header")
        header.setStyleSheet("""
            QFrame#header {
                background-color: #1E1E2E;
                border-bottom: 2px solid #FF4081;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 20, 30, 20)
        
        title = QLabel("📊 Analytics")
        title.setObjectName("title")
        title.setStyleSheet("color: #FFFFFF; font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Period selector
        period_label = QLabel("Period:")
        period_label.setStyleSheet("color: #B0B0C0;")
        header_layout.addWidget(period_label)
        
        self.period_combo = QComboBox()
        self.period_combo.addItem("Last 7 Days", 7)
        self.period_combo.addItem("Last 30 Days", 30)
        self.period_combo.addItem("Last 90 Days", 90)
        self.period_combo.setCurrentIndex(1)  # Default 30 days
        self.period_combo.currentIndexChanged.connect(self.refresh)
        self.period_combo.setStyleSheet("""
            QComboBox {
                background-color: #252535;
                color: #FFFFFF;
                border: 1px solid #FF4081;
                border-radius: 5px;
                padding: 5px;
                min-width: 120px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #252535;
                color: #FFFFFF;
                selection-background-color: #FF4081;
            }
        """)
        header_layout.addWidget(self.period_combo)
        
        return header
    
    def _create_overview_section(self):
        """Create overview statistics"""
        section = QFrame()
        section.setObjectName("card")
        section.setStyleSheet("""
            QFrame#card {
                background-color: #1E1E2E;
                border-radius: 8px;
                border: 1px solid #2A2A3E;
            }
        """)
        layout = QVBoxLayout(section)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Section title
        title = QLabel("📈 Overview")
        title.setObjectName("subtitle")
        title.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Stats grid
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        self.overview_widgets = {}
        
        stats = [
            ("total_habits", "Total Habits", "#FF4081"),
            ("total_completions", "Total Completions", "#4CAF50"),
            ("completion_rate", "Avg Completion Rate", "#00BCD4"),
            ("active_streaks", "Active Streaks", "#FF9800")
        ]
        
        for stat_id, label, color in stats:
            card = self._create_stat_card(label, "0", color)
            self.overview_widgets[stat_id] = card
            stats_layout.addWidget(card)
        
        layout.addLayout(stats_layout)
        
        return section
    
    def _create_stat_card(self, label, value, color):
        """Create individual stat card"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #252535;
                border-radius: 8px;
                border: 1px solid #2A2A3E;
                border-left: 3px solid {color};
                padding: 15px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 0)
        
        value_label = QLabel(value)
        value_label.setObjectName("stat_number")
        value_label.setStyleSheet(f"color: {color}; font-size: 36px; font-weight: bold;")
        layout.addWidget(value_label)
        
        label_widget = QLabel(label)
        label_widget.setObjectName("stat_label")
        layout.addWidget(label_widget)
        
        card.value_label = value_label
        return card
    
    def _create_habit_stats_section(self):
        """Create per-habit statistics"""
        section = QFrame()
        section.setObjectName("card")
        section.setStyleSheet("""
            QFrame#card {
                background-color: #1E1E2E;
                border-radius: 8px;
                border: 1px solid #2A2A3E;
            }
        """)
        layout = QVBoxLayout(section)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("🎯 Habit Performance")
        title.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Container for habit rows
        self.habit_stats_container = QWidget()
        self.habit_stats_layout = QVBoxLayout(self.habit_stats_container)
        self.habit_stats_layout.setSpacing(10)
        self.habit_stats_layout.setContentsMargins(0, 0, 0, 0)
        
        layout.addWidget(self.habit_stats_container)
        
        return section
    
    def _create_heatmap_section(self):
        """Create calendar heatmap section"""
        section = QFrame()
        section.setObjectName("card")
        section.setStyleSheet("""
            QFrame#card {
                background-color: #1E1E2E;
                border-radius: 8px;
                border: 1px solid #2A2A3E;
            }
        """)
        layout = QVBoxLayout(section)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("🗓️ Completion Heatmap")
        title.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Create heatmap widget
        self.heatmap = AllHabitsHeatmap()
        layout.addWidget(self.heatmap)
        
        return section
    
    def _create_charts_section(self):
        """Create charts section"""
        section = QFrame()
        section.setObjectName("card")
        section.setStyleSheet("""
            QFrame#card {
                background-color: #1E1E2E;
                border-radius: 8px;
                border: 1px solid #2A2A3E;
            }
        """)
        layout = QVBoxLayout(section)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("📉 Progress Charts")
        title.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Charts container - vertical layout
        charts_container = QWidget()
        charts_layout = QVBoxLayout(charts_container)
        charts_layout.setSpacing(25)
        charts_layout.setContentsMargins(0, 0, 0, 0)
        
        # Line chart
        self.line_chart = CompletionLineChart()
        charts_layout.addWidget(self.line_chart)
        
        # Bar chart
        self.bar_chart = HabitComparisonBar()
        charts_layout.addWidget(self.bar_chart)
        
        layout.addWidget(charts_container)
        
        return section
    
    def _create_weekly_overview(self):
        """Create weekly completion overview"""
        section = QFrame()
        section.setObjectName("card")
        section.setStyleSheet("""
            QFrame#card {
                background-color: #1E1E2E;
                border-radius: 8px;
                border: 1px solid #2A2A3E;
            }
        """)
        layout = QVBoxLayout(section)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("📅 Last 7 Days Overview")
        title.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Day by day grid
        self.weekly_container = QWidget()
        self.weekly_layout = QHBoxLayout(self.weekly_container)
        self.weekly_layout.setSpacing(8)
        
        layout.addWidget(self.weekly_container)
        
        return section
    
    def refresh(self):
        """Refresh analytics data"""
        period_days = self.period_combo.currentData()
        
        # Calculate overview stats
        habits = self.habit_mgr.get_all_habits()
        total_habits = len(habits)
        
        start_date = days_ago(period_days - 1)
        end_date = today()
        
        total_completions = 0
        active_streaks = 0
        completion_rates = []
        
        for habit in habits:
            # Get completions in period
            completions = self.completion_mgr.get_completions_for_period(
                habit.id, start_date, end_date
            )
            
            completed = sum(1 for c in completions if c.completed)
            total_completions += completed
            
            # Completion rate
            rate = (completed / period_days) * 100 if period_days > 0 else 0
            completion_rates.append(rate)
            
            # Active streaks
            status = self.streak_calc.get_streak_status(habit)
            if status['current_streak'] > 0:
                active_streaks += 1
        
        avg_completion_rate = sum(completion_rates) / len(completion_rates) if completion_rates else 0
        
        # Update overview
        self.overview_widgets['total_habits'].value_label.setText(str(total_habits))
        self.overview_widgets['total_completions'].value_label.setText(str(total_completions))
        self.overview_widgets['completion_rate'].value_label.setText(f"{avg_completion_rate:.0f}%")
        self.overview_widgets['active_streaks'].value_label.setText(str(active_streaks))
        
        # Update per-habit stats
        self._update_habit_stats(habits, start_date, end_date, period_days)
        
        # Update heatmap
        self.heatmap.load_data(habits)
        
        # Update charts
        if habits:
            # Line chart: show first habit or all habits comparison
            if len(habits) == 1:
                self.line_chart.plot_habit(habits[0], period_days)
            else:
                self.line_chart.plot_multiple_habits(habits, period_days)
            
            # Bar chart: comparison
            self.bar_chart.plot_habits(habits, period_days)
        
        # Update weekly overview
        self._update_weekly_overview(habits)
    
    def _update_habit_stats(self, habits, start_date, end_date, period_days):
        """Update per-habit statistics"""
        # Clear existing
        while self.habit_stats_layout.count():
            item = self.habit_stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if not habits:
            return
        
        # Create row for each habit
        for habit in habits:
            completions = self.completion_mgr.get_completions_for_period(
                habit.id, start_date, end_date
            )
            
            completed = sum(1 for c in completions if c.completed)
            rate = (completed / period_days) * 100 if period_days > 0 else 0
            streak = self.streak_calc.calculate_current_streak(habit)
            
            # Time spent (for time-based habits)
            total_seconds = sum(c.time_spent for c in completions if c.completed)
            total_minutes = total_seconds // 60
            
            row = self._create_habit_stat_row(habit, completed, rate, streak, total_minutes)
            self.habit_stats_layout.addWidget(row)
    
    def _create_habit_stat_row(self, habit, completed, rate, streak, total_minutes):
        """Create a stat row for one habit"""
        row = QFrame()
        row.setStyleSheet("background-color: #2A2A3E; border-radius: 6px; padding: 10px;")
        
        layout = QHBoxLayout(row)
        layout.setSpacing(15)
        
        # Color bar
        color_bar = QFrame()
        color_bar.setFixedWidth(4)
        color_bar.setFixedHeight(40)
        color_bar.setStyleSheet(f"background-color: {habit.color}; border-radius: 2px;")
        layout.addWidget(color_bar)
        
        # Name
        name_label = QLabel(habit.name)
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        name_label.setFont(font)
        name_label.setFixedWidth(200)
        layout.addWidget(name_label)
        
        # Stats
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(30)
        
        # Completions
        comp_label = QLabel(f"✓ {completed} times")
        comp_label.setFixedWidth(100)
        stats_layout.addWidget(comp_label)
        
        # Rate
        rate_label = QLabel(f"📊 {rate:.0f}%")
        rate_label.setFixedWidth(80)
        stats_layout.addWidget(rate_label)
        
        # Streak
        streak_label = QLabel(f"🔥 {streak} days")
        streak_label.setObjectName("streak_label")
        streak_label.setFixedWidth(100)
        stats_layout.addWidget(streak_label)
        
        # Time (for time-based)
        if habit.is_time_based():
            time_label = QLabel(f"⏱️ {total_minutes} min")
            time_label.setFixedWidth(100)
            stats_layout.addWidget(time_label)
        
        layout.addLayout(stats_layout)
        layout.addStretch()
        
        return row
    
    def _update_weekly_overview(self, habits):
        """Update weekly day-by-day view"""
        # Clear existing
        while self.weekly_layout.count():
            item = self.weekly_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Get last 7 days
        days = get_last_n_days(7)
        
        for day in days:
            day_widget = self._create_day_widget(day, habits)
            self.weekly_layout.addWidget(day_widget)
    
    def _create_day_widget(self, check_date, habits):
        """Create widget for one day"""
        widget = QFrame()
        widget.setStyleSheet("background-color: #2A2A3E; border-radius: 8px; padding: 10px;")
        
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(5)
        
        # Day name
        day_name = check_date.strftime("%a")
        day_label = QLabel(day_name)
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        day_label.setFont(font)
        day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(day_label)
        
        # Date
        date_label = QLabel(check_date.strftime("%d"))
        date_label.setObjectName("muted")
        date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(date_label)
        
        # Completion count
        completed = 0
        for habit in habits:
            if self.completion_mgr.is_completed(habit.id, check_date):
                completed += 1
        
        total = len(habits)
        rate = (completed / total * 100) if total > 0 else 0
        
        # Count
        count_label = QLabel(f"{completed}/{total}")
        count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        count_label.setFont(font)
        
        # Color based on completion rate
        if rate >= 80:
            count_label.setStyleSheet("color: #4CAF50;")
        elif rate >= 50:
            count_label.setStyleSheet("color: #FF9800;")
        else:
            count_label.setStyleSheet("color: #F44336;")
        
        layout.addWidget(count_label)
        
        return widget