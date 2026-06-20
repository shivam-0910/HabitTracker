"""
Charts Widget - Interactive charts using matplotlib
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QWheelEvent
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib import rcParams
from datetime import date, timedelta
import warnings

from logic.completion_manager import CompletionManager
from utils.date_utils import today, days_ago, get_last_n_days

# Suppress matplotlib warnings
warnings.filterwarnings('ignore', message='Tight layout not applied')
rcParams['font.size'] = 9


class CompletionLineChart(QWidget):
    """Line chart showing completion trend over time"""
    
    def __init__(self):
        super().__init__()
        self.completion_mgr = CompletionManager()
        self.figure = Figure(figsize=(10, 4), facecolor='#1E1E2E', dpi=100)
        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.15)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.setMinimumHeight(350)
        self.setMinimumWidth(900)
        
        # Override canvas wheel event
        self.canvas.wheelEvent = self._canvas_wheel_event
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.canvas)
    
    def _canvas_wheel_event(self, event):
        """Pass wheel events to parent widget"""
        parent = self.parent()
        if parent:
            parent.wheelEvent(event)
        else:
            event.accept()
    
    def wheelEvent(self, event):
        """Handle wheel events"""
        parent = self.parent()
        if parent:
            parent.wheelEvent(event)
        else:
            event.accept()
    
    def plot_habit(self, habit, days=30):
        """Plot completion trend for a habit"""
        if not habit:
            return
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Style
        ax.set_facecolor('#2A2A3E')
        ax.spines['bottom'].set_color('#707085')
        ax.spines['left'].set_color('#707085')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors='#B0B0C0')
        
        # Get data
        dates = get_last_n_days(days)
        completions = []
        
        for d in dates:
            completed = 1 if self.completion_mgr.is_completed(habit.id, d) else 0
            completions.append(completed)
        
        # Calculate rolling average (7-day)
        if len(completions) >= 7:
            rolling_avg = []
            for i in range(len(completions)):
                if i < 6:
                    rolling_avg.append(None)
                else:
                    avg = sum(completions[i-6:i+1]) / 7
                    rolling_avg.append(avg)
        else:
            rolling_avg = [None] * len(completions)
        
        # Plot
        date_labels = [d.strftime('%m/%d') for d in dates]
        
        # Completions as bars
        ax.bar(date_labels, completions, color='#4CAF50', alpha=0.6, label='Completed')
        
        # Rolling average line
        if any(x is not None for x in rolling_avg):
            ax.plot(date_labels, rolling_avg, color='#FF4081', linewidth=2, 
                   label='7-day avg', marker='o', markersize=3)
        
        # Labels
        ax.set_title(f'{habit.name} - Last {days} Days', 
                    color='#FFFFFF', fontsize=11, pad=10)
        ax.set_xlabel('Date', color='#B0B0C0', fontsize=9)
        ax.set_ylabel('Completed', color='#B0B0C0', fontsize=9)
        ax.legend(facecolor='#2A2A3E', edgecolor='#707085', 
                 labelcolor='#B0B0C0', fontsize=8, loc='upper left')
        
        # Rotate date labels
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8)
        plt.setp(ax.yaxis.get_majorticklabels(), fontsize=8)
        
        self.canvas.draw()
    
    def plot_multiple_habits(self, habits, days=30):
        """Plot multiple habits comparison"""
        if not habits:
            return
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Style
        ax.set_facecolor('#2A2A3E')
        ax.spines['bottom'].set_color('#707085')
        ax.spines['left'].set_color('#707085')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors='#B0B0C0')
        
        # Get dates
        dates = get_last_n_days(days)
        date_labels = [d.strftime('%m/%d') for d in dates]
        
        # Plot each habit
        colors = ['#FF4081', '#00BCD4', '#4CAF50', '#FF9800', '#9C27B0']
        
        for i, habit in enumerate(habits[:5]):  # Max 5 habits
            completions = []
            for d in dates:
                completed = 1 if self.completion_mgr.is_completed(habit.id, d) else 0
                completions.append(completed)
            
            # Calculate rolling average
            rolling_avg = []
            for j in range(len(completions)):
                if j < 6:
                    rolling_avg.append(0)
                else:
                    avg = sum(completions[j-6:j+1]) / 7
                    rolling_avg.append(avg)
            
            color = colors[i % len(colors)]
            ax.plot(date_labels, rolling_avg, color=color, linewidth=2,
                   label=habit.name, marker='o', markersize=3)
        
        # Labels
        ax.set_title(f'Habits Comparison - Last {days} Days',
                    color='#FFFFFF', fontsize=11, pad=10)
        ax.set_xlabel('Date', color='#B0B0C0', fontsize=9)
        ax.set_ylabel('7-day Average', color='#B0B0C0', fontsize=9)
        ax.legend(facecolor='#2A2A3E', edgecolor='#707085',
                 labelcolor='#B0B0C0', loc='upper left', fontsize=7, ncol=2)
        
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8)
        plt.setp(ax.yaxis.get_majorticklabels(), fontsize=8)
        
        self.canvas.draw()


class HabitComparisonBar(QWidget):
    """Bar chart comparing habit completion rates"""
    
    def __init__(self):
        super().__init__()
        self.completion_mgr = CompletionManager()
        self.figure = Figure(figsize=(10, 4), facecolor='#1E1E2E', dpi=100)
        self.figure.subplots_adjust(left=0.15, right=0.95, top=0.9, bottom=0.1)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.setMinimumHeight(350)
        self.setMinimumWidth(900)
        
        # Override canvas wheel event
        self.canvas.wheelEvent = self._canvas_wheel_event
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.canvas)
    
    def _canvas_wheel_event(self, event):
        """Pass wheel events to parent widget"""
        parent = self.parent()
        if parent:
            parent.wheelEvent(event)
        else:
            event.accept()
    
    def wheelEvent(self, event):
        """Handle wheel events"""
        parent = self.parent()
        if parent:
            parent.wheelEvent(event)
        else:
            event.accept()
    
    def plot_habits(self, habits, days=30):
        """Plot habit comparison"""
        if not habits:
            return
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Style
        ax.set_facecolor('#2A2A3E')
        ax.spines['bottom'].set_color('#707085')
        ax.spines['left'].set_color('#707085')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors='#B0B0C0')
        
        # Calculate completion rates
        names = []
        rates = []
        colors_list = []
        
        start_date = days_ago(days - 1)
        end_date = today()
        
        for habit in habits:
            completions = self.completion_mgr.get_completions_for_period(
                habit.id, start_date, end_date
            )
            
            completed = sum(1 for c in completions if c.completed)
            rate = (completed / days) * 100
            
            names.append(habit.name)
            rates.append(rate)
            colors_list.append(habit.color)
        
        # Plot bars
        bars = ax.barh(names, rates, color=colors_list, edgecolor='#707085')
        
        # Add percentage labels
        for i, (bar, rate) in enumerate(zip(bars, rates)):
            ax.text(rate + 1, i, f'{rate:.0f}%',
                   va='center', color='#B0B0C0', fontsize=10)
        
        # Labels
        ax.set_title(f'Completion Rate - Last {days} Days',
                    color='#FFFFFF', fontsize=11, pad=10)
        ax.set_xlabel('Completion Rate (%)', color='#B0B0C0', fontsize=9)
        ax.set_xlim(0, 110)
        
        # Grid
        ax.grid(axis='x', alpha=0.2, color='#707085')
        
        plt.setp(ax.yaxis.get_majorticklabels(), fontsize=8)
        
        self.canvas.draw()