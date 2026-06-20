"""
Edit Habit Dialog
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


class EditHabitDialog(QDialog):
    """Dialog for editing an existing habit"""
    
    def __init__(self, habit: Habit, parent=None):
        super().__init__(parent)
        self.habit = habit
        self.habit_mgr = HabitManager()
        
        self.setWindowTitle("Edit Habit")
        self.setMinimumWidth(500)
        self.setModal(True)
        
        self.setup_ui()
        self.load_habit_data()
    
    def setup_ui(self):
        """Setup dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Edit Habit")
        title.setObjectName("title")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Habit name
        layout.addWidget(QLabel("Habit Name *"))
        self.name_input = QLineEdit()
        self.name_input.setMinimumHeight(35)
        layout.addWidget(self.name_input)
        
        # Description
        layout.addWidget(QLabel("Description (optional)"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(70)
        self.desc_input.setMinimumHeight(60)
        layout.addWidget(self.desc_input)
        
        # Type (read-only for existing habits)
        type_label = QLabel(f"Type: {'✓ Checkbox' if self.habit.is_checkbox() else '⏱️ Time-Based'}")
        type_label.setObjectName("muted")
        layout.addWidget(type_label)
        
        # Target time (only for time-based)
        if self.habit.is_time_based():
            layout.addWidget(QLabel("Target Time"))
            time_layout = QHBoxLayout()
            
            self.target_time_input = QSpinBox()
            self.target_time_input.setMinimum(1)
            self.target_time_input.setMaximum(480)
            self.target_time_input.setSingleStep(1)
            self.target_time_input.setSuffix(" minutes")
            self.target_time_input.setMinimumHeight(35)
            time_layout.addWidget(self.target_time_input)
            time_layout.addStretch()
            
            layout.addLayout(time_layout)
        
        # Streak rule
        layout.addWidget(QLabel("Streak Rule"))
        self.streak_combo = QComboBox()
        self.streak_combo.addItem("🔥 Strict - Miss 1 day = Reset", STREAK_RULES['STRICT'])
        self.streak_combo.addItem("💪 Flexible - 1 day grace period", STREAK_RULES['FLEXIBLE'])
        self.streak_combo.addItem("⚙️ Custom - Set your own rule", STREAK_RULES['CUSTOM'])
        self.streak_combo.currentIndexChanged.connect(self.on_streak_rule_changed)
        self.streak_combo.setMinimumHeight(35)
        layout.addWidget(self.streak_combo)
        
        # Grace period
        self.grace_frame = QFrame()
        grace_layout = QVBoxLayout(self.grace_frame)
        grace_layout.setContentsMargins(10, 10, 10, 10)
        grace_layout.setSpacing(8)
        
        grace_layout.addWidget(QLabel("Grace Period:"))
        grace_input_layout = QHBoxLayout()
        self.grace_input = QSpinBox()
        self.grace_input.setMinimum(1)
        self.grace_input.setMaximum(7)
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
        
        save_btn = QPushButton("Save Changes")
        save_btn.setObjectName("primary_button")
        save_btn.clicked.connect(self.save_changes)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    
    def load_habit_data(self):
        """Load existing habit data into form"""
        self.name_input.setText(self.habit.name)
        self.desc_input.setPlainText(self.habit.description)
        
        if self.habit.is_time_based():
            self.target_time_input.setValue(self.habit.target_time)
        
        # Set streak rule
        index = self.streak_combo.findData(self.habit.streak_rule)
        if index >= 0:
            self.streak_combo.setCurrentIndex(index)
        
        self.grace_input.setValue(self.habit.grace_period)
        
        # Set color
        for btn in self.color_buttons:
            if btn.color == self.habit.color:
                btn.setChecked(True)
                break
    
    def on_streak_rule_changed(self, index):
        """Handle streak rule change"""
        rule = self.streak_combo.currentData()
        if rule == STREAK_RULES['CUSTOM']:
            self.grace_frame.show()
        else:
            self.grace_frame.hide()
    
    def save_changes(self):
        """Save habit changes"""
        # Validate
        name = self.name_input.text().strip()
        if not name:
            return
        
        # Get selected color
        selected_color = self.habit.color
        for btn in self.color_buttons:
            if btn.isChecked():
                selected_color = btn.color
                break
        
        # Update habit object
        self.habit.name = name
        self.habit.description = self.desc_input.toPlainText().strip()
        self.habit.color = selected_color
        self.habit.streak_rule = self.streak_combo.currentData()
        self.habit.grace_period = self.grace_input.value()
        
        if self.habit.is_time_based():
            self.habit.target_time = self.target_time_input.value()
        
        # Save to database
        try:
            self.habit_mgr.update_habit(self.habit)
            self.accept()
        except Exception as e:
            print(f"Error updating habit: {e}")