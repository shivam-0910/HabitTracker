"""
Add Habit Dialog - Create new habits
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QTextEdit, QComboBox, QSpinBox,
    QPushButton, QFrame, QButtonGroup, QRadioButton,
    QScrollArea, QWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from models.habit import Habit
from logic.habit_manager import HabitManager
from config.settings import HABIT_TYPES, STREAK_RULES, COLORS


class AddHabitDialog(QDialog):
    """Dialog for creating a new habit"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.habit_mgr = HabitManager()
        
        self.setWindowTitle("Add New Habit")
        self.setMinimumWidth(600)
        self.setMinimumHeight(700)
        self.setModal(True)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Create New Habit")
        title.setObjectName("title")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Habit name
        layout.addWidget(QLabel("Habit Name *"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g., Morning Workout, Read 30 mins")
        self.name_input.setMinimumHeight(35)
        layout.addWidget(self.name_input)
        
        # Description
        layout.addWidget(QLabel("Description (optional)"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("What is this habit about?")
        self.desc_input.setMaximumHeight(70)
        self.desc_input.setMinimumHeight(60)
        layout.addWidget(self.desc_input)
        
        # Habit type selection
        layout.addWidget(QLabel("Habit Type *"))
        type_layout = QHBoxLayout()
        
        self.type_group = QButtonGroup()
        
        self.checkbox_radio = QRadioButton("✓ Checkbox (Yes/No)")
        self.checkbox_radio.setChecked(True)
        self.checkbox_radio.toggled.connect(self.on_type_changed)
        self.type_group.addButton(self.checkbox_radio)
        type_layout.addWidget(self.checkbox_radio)
        
        self.time_radio = QRadioButton("⏱️ Time-Based")
        self.type_group.addButton(self.time_radio)
        type_layout.addWidget(self.time_radio)
        
        layout.addLayout(type_layout)
        
        # Target time (for time-based habits)
        self.time_frame = QFrame()
        time_layout = QVBoxLayout(self.time_frame)
        time_layout.setContentsMargins(10, 10, 10, 10)
        time_layout.setSpacing(8)
        
        time_layout.addWidget(QLabel("Target Time:"))
        time_input_layout = QHBoxLayout()
        self.target_time_input = QSpinBox()
        self.target_time_input.setMinimum(1)
        self.target_time_input.setMaximum(480)
        self.target_time_input.setValue(30)
        self.target_time_input.setSingleStep(1)
        self.target_time_input.setSuffix(" minutes")
        self.target_time_input.setMinimumHeight(35)
        time_input_layout.addWidget(self.target_time_input)
        time_input_layout.addStretch()
        time_layout.addLayout(time_input_layout)
        
        self.time_frame.hide()
        layout.addWidget(self.time_frame)
        
        # Streak rule
        layout.addWidget(QLabel("Streak Rule"))
        self.streak_combo = QComboBox()
        self.streak_combo.addItem("🔥 Strict - Miss 1 day = Reset", STREAK_RULES['STRICT'])
        self.streak_combo.addItem("💪 Flexible - 1 day grace period", STREAK_RULES['FLEXIBLE'])
        self.streak_combo.addItem("⚙️ Custom - Set your own rule", STREAK_RULES['CUSTOM'])
        self.streak_combo.currentIndexChanged.connect(self.on_streak_rule_changed)
        self.streak_combo.setMinimumHeight(35)
        layout.addWidget(self.streak_combo)
        
        # Grace period (for custom rule)
        self.grace_frame = QFrame()
        grace_layout = QVBoxLayout(self.grace_frame)
        grace_layout.setContentsMargins(10, 10, 10, 10)
        grace_layout.setSpacing(8)
        
        grace_layout.addWidget(QLabel("Grace Period:"))
        grace_input_layout = QHBoxLayout()
        self.grace_input = QSpinBox()
        self.grace_input.setMinimum(1)
        self.grace_input.setMaximum(7)
        self.grace_input.setValue(1)
        self.grace_input.setSuffix(" day(s)")
        self.grace_input.setMinimumHeight(35)
        grace_input_layout.addWidget(self.grace_input)
        grace_input_layout.addStretch()
        grace_layout.addLayout(grace_input_layout)
        
        self.grace_frame.hide()
        layout.addWidget(self.grace_frame)
        
        # Color picker
        layout.addWidget(QLabel("Color"))
        color_layout = QHBoxLayout()
        
        self.color_buttons = []
        colors = [
            COLORS['primary'], COLORS['secondary'], COLORS['success'],
            COLORS['warning'], COLORS['danger'], COLORS['accent']
        ]
        
        self.color_group = QButtonGroup()
        for i, color in enumerate(colors):
            btn = QPushButton()
            btn.setFixedSize(40, 40)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    border-radius: 20px;
                    border: 3px solid transparent;
                }}
                QPushButton:checked {{
                    border-color: white;
                }}
            """)
            btn.setCheckable(True)
            btn.color = color
            if i == 0:
                btn.setChecked(True)
            self.color_group.addButton(btn)
            color_layout.addWidget(btn)
            self.color_buttons.append(btn)
        
        color_layout.addStretch()
        layout.addLayout(color_layout)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary_button")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        create_btn = QPushButton("Create Habit")
        create_btn.setObjectName("primary_button")
        create_btn.clicked.connect(self.create_habit)
        button_layout.addWidget(create_btn)
        
        layout.addLayout(button_layout)
    
    
    def on_type_changed(self, checked):
        """Handle habit type change"""
        if self.checkbox_radio.isChecked():
            self.time_frame.hide()
        else:
            self.time_frame.show()
    
    def on_streak_rule_changed(self, index):
        """Handle streak rule change"""
        rule = self.streak_combo.currentData()
        if rule == STREAK_RULES['CUSTOM']:
            self.grace_frame.show()
        else:
            self.grace_frame.hide()
    
    def create_habit(self):
        """Create the habit"""
        from PySide6.QtWidgets import QMessageBox
        
        # Validate
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter a habit name")
            return
        
        # Get selected color
        selected_color = COLORS['primary']
        for btn in self.color_buttons:
            if btn.isChecked():
                selected_color = btn.color
                break
        
        # Create habit object
        habit = Habit(
            name=name,
            description=self.desc_input.toPlainText().strip(),
            type=HABIT_TYPES['TIME_BASED'] if self.time_radio.isChecked() else HABIT_TYPES['CHECKBOX'],
            target_time=self.target_time_input.value() if self.time_radio.isChecked() else 0,
            color=selected_color,
            streak_rule=self.streak_combo.currentData(),
            grace_period=self.grace_input.value() if self.streak_combo.currentData() == STREAK_RULES['CUSTOM'] else 1
        )
        
        # Save to database
        try:
            self.habit_mgr.create_habit(habit)
            self.accept()  # Close dialog
        except ValueError as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Validation Error", str(e))
        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Error", f"Failed to create habit: {str(e)}")
            print(f"Error creating habit: {e}")