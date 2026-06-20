"""
Time Input Widget - Clean timer-only approach
ONLY tracks elapsed time via timer, NO manual input
"""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QProgressBar
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont
from datetime import datetime


class TimeInputWidget(QWidget):
    """Simple timer widget - tracks elapsed seconds accurately"""
    
    time_changed = Signal(int)  # Emits elapsed SECONDS
    
    def __init__(self, target_minutes=0):
        super().__init__()
        self.target_seconds = target_minutes * 60
        self.elapsed_seconds = 0
        self.timer_running = False
        self.start_timestamp = None
        
        self.setup_ui()
        
        # Timer ticks every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
    
    def setup_ui(self):
        """Setup UI - only button and progress bar"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # Start/Stop button
        self.timer_btn = QPushButton("▶ Start Timer")
        self.timer_btn.setObjectName("secondary_button")
        self.timer_btn.setFixedWidth(160)
        self.timer_btn.setFixedHeight(40)
        self.timer_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.timer_btn.clicked.connect(self.toggle_timer)
        layout.addWidget(self.timer_btn)
        
        # Progress bar with time display
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedWidth(350)
        self.progress_bar.setFixedHeight(40)
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        self.progress_bar.setFont(font)
        layout.addWidget(self.progress_bar)
        
        # Initialize display
        self._update_display()
        
        layout.addStretch()
    
    def set_elapsed_seconds(self, seconds):
        """Set initial elapsed time from database"""
        self.elapsed_seconds = seconds
        self._update_display()
    
    def toggle_timer(self):
        """Start/Stop the timer"""
        if not self.timer_running:
            self.start_timer()
        else:
            self.stop_timer()
    
    def start_timer(self):
        """Start the timer from current elapsed time"""
        self.timer_running = True
        self.start_timestamp = datetime.now()
        
        self.timer.start(1000)  # Update every second
        
        # Update button
        self.timer_btn.setText("⏹ Stop Timer")
        self.timer_btn.setObjectName("delete_button")
        self.timer_btn.setStyle(self.timer_btn.style())  # Force style refresh
    
    def stop_timer(self):
        """Stop the timer and save"""
        self.timer_running = False
        self.timer.stop()
        
        # Calculate final elapsed time
        if self.start_timestamp:
            elapsed = (datetime.now() - self.start_timestamp).total_seconds()
            self.elapsed_seconds += int(elapsed)
            self.start_timestamp = None
        
        # Update button
        self.timer_btn.setText("▶ Resume Timer")
        self.timer_btn.setObjectName("secondary_button")
        self.timer_btn.setStyle(self.timer_btn.style())  # Force style refresh
        
        # Update display
        self._update_display()
        
        # Emit signal to save (in SECONDS)
        self.time_changed.emit(self.elapsed_seconds)
    
    def update_timer(self):
        """Update display while timer is running"""
        if self.start_timestamp:
            current_elapsed = (datetime.now() - self.start_timestamp).total_seconds()
            total_seconds = self.elapsed_seconds + int(current_elapsed)
            self._update_display(total_seconds)
    
    def _update_display(self, display_seconds=None):
        """Update progress bar with time and percentage"""
        if display_seconds is None:
            display_seconds = self.elapsed_seconds
        
        # Format time
        minutes = display_seconds // 60
        seconds = display_seconds % 60
        target_minutes = self.target_seconds // 60
        
        # Calculate progress (capped at 100%)
        if self.target_seconds > 0:
            percentage = min(100, int((display_seconds / self.target_seconds) * 100))
        else:
            percentage = 0
        
        # Update progress bar
        self.progress_bar.setValue(percentage)
        self.progress_bar.setFormat(f"{minutes:02d}:{seconds:02d} / {target_minutes} min ({percentage}%)")
        
        # Change color when completed
        if percentage >= 100:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background-color: #4CAF50;
                }
            """)
        else:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background-color: #00BCD4;
                }
            """)
    
    def get_elapsed_seconds(self):
        """Get current elapsed time in seconds"""
        if self.timer_running and self.start_timestamp:
            current_elapsed = (datetime.now() - self.start_timestamp).total_seconds()
            return self.elapsed_seconds + int(current_elapsed)
        return self.elapsed_seconds