"""
Main Application Window with collapsible sidebar
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QStackedWidget, QFrame
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon
from config.settings import WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, APP_NAME

# Import screens (we'll create these next)
from ui.screens.dashboard import DashboardScreen
from ui.screens.all_habits import AllHabitsScreen
from ui.screens.analytics import AnalyticsScreen
from ui.screens.sync_screen import SyncScreen


class MainWindow(QMainWindow):
    """Main application window with collapsible sidebar navigation"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        
        self.sidebar_collapsed = False
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout (horizontal: sidebar + content)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create sidebar
        self.sidebar = self._create_sidebar()
        main_layout.addWidget(self.sidebar)
        
        # Create content area
        self.content_area = self._create_content_area()
        main_layout.addWidget(self.content_area, 1)  # Stretch factor 1
        
        # Show dashboard by default
        self.show_dashboard()
    
    def _create_sidebar(self):
        """Create navigation sidebar"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(5)
        
        # Toggle button at top
        toggle_btn = QPushButton("◀")
        toggle_btn.setObjectName("icon_button")
        toggle_btn.setFixedSize(40, 40)
        toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        toggle_btn.setToolTip("Collapse sidebar")
        toggle_btn.clicked.connect(self.toggle_sidebar)
        
        toggle_layout = QHBoxLayout()
        toggle_layout.addStretch()
        toggle_layout.addWidget(toggle_btn)
        toggle_layout.addSpacing(10)
        layout.addLayout(toggle_layout)
        
        self.toggle_btn = toggle_btn
        
        layout.addSpacing(10)
        
        # App title/logo
        self.title_label = QLabel("🎯 Habit Tracker")
        self.title_label.setObjectName("title")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)
        
        layout.addSpacing(30)
        
        # Navigation buttons
        self.nav_buttons = {}
        
        nav_items = [
            ("dashboard", "🏠 Dashboard", self.show_dashboard),
            ("habits", "📋 All Habits", self.show_all_habits),
            ("analytics", "📊 Analytics", self.show_analytics),
            ("sync", "🔄 Backup & Sync", self.show_sync)
        ]
        
        for btn_id, text, callback in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("nav_button")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(callback)
            btn.clicked.connect(lambda checked, b=btn: self._on_nav_button_clicked(b))
            layout.addWidget(btn)
            self.nav_buttons[btn_id] = btn
        
        layout.addStretch()
        
        # Version label at bottom
        self.version_label = QLabel("v1.0.0")
        self.version_label.setObjectName("muted")
        self.version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.version_label)
        
        return sidebar
    
    def toggle_sidebar(self):
        """Toggle sidebar collapse/expand"""
        if self.sidebar_collapsed:
            # Expand
            self.sidebar.setFixedWidth(250)
            self.toggle_btn.setText("◀")
            self.toggle_btn.setToolTip("Collapse sidebar")
            self.title_label.show()
            self.version_label.show()
            
            # Show button text
            for btn in self.nav_buttons.values():
                btn.setText(btn.property("full_text"))
        else:
            # Collapse
            self.sidebar.setFixedWidth(70)
            self.toggle_btn.setText("▶")
            self.toggle_btn.setToolTip("Expand sidebar")
            self.title_label.hide()
            self.version_label.hide()
            
            # Store full text and show only emoji
            for btn_id, btn in self.nav_buttons.items():
                full_text = btn.text()
                btn.setProperty("full_text", full_text)
                emoji = full_text.split()[0]  # Get first part (emoji)
                btn.setText(emoji)
        
        self.sidebar_collapsed = not self.sidebar_collapsed
    
    def _create_content_area(self):
        """Create stacked widget for different screens"""
        self.stack = QStackedWidget()
        
        # Create all screens
        self.dashboard_screen = DashboardScreen()
        self.habits_screen = AllHabitsScreen()
        self.analytics_screen = AnalyticsScreen()
        self.sync_screen = SyncScreen()
        
        # Connect signal to refresh dashboard when habits change
        self.habits_screen.habits_changed.connect(self.dashboard_screen._load_habits)
        self.habits_screen.habits_changed.connect(self.dashboard_screen._update_stats)
        
        # Add to stack
        self.stack.addWidget(self.dashboard_screen)
        self.stack.addWidget(self.habits_screen)
        self.stack.addWidget(self.analytics_screen)
        self.stack.addWidget(self.sync_screen)
        
        return self.stack
    
    def _on_nav_button_clicked(self, clicked_button):
        """Handle navigation button clicks"""
        # Uncheck all buttons except the clicked one
        for btn in self.nav_buttons.values():
            if btn != clicked_button:
                btn.setChecked(False)
        clicked_button.setChecked(True)
    
    def show_dashboard(self):
        """Show dashboard screen"""
        self.stack.setCurrentWidget(self.dashboard_screen)
        self.nav_buttons["dashboard"].setChecked(True)
        self.dashboard_screen.refresh()
    
    def show_all_habits(self):
        """Show all habits screen"""
        self.stack.setCurrentWidget(self.habits_screen)
        self.nav_buttons["habits"].setChecked(True)
        self.habits_screen.refresh()
    
    def show_analytics(self):
        """Show analytics screen"""
        self.stack.setCurrentWidget(self.analytics_screen)
        self.nav_buttons["analytics"].setChecked(True)
        self.analytics_screen.refresh()
    
    def show_sync(self):
        """Show sync screen"""
        self.stack.setCurrentWidget(self.sync_screen)
        self.nav_buttons["sync"].setChecked(True)
        self.sync_screen.refresh()