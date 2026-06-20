"""
Application Configuration
"""
import os

# Application Info
APP_NAME = "Habit Tracker Pro"
APP_VERSION = "1.0.0"
AUTHOR = "Your Name"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
BACKUP_DIR = os.path.join(DATA_DIR, 'backups')
DB_PATH = os.path.join(DATA_DIR, 'habits.db')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
ICONS_DIR = os.path.join(ASSETS_DIR, 'icons')

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)

# Vibrant Color Scheme
COLORS = {
    # Primary Colors
    'primary': '#FF4081',        # Pink - Main accent
    'secondary': '#00BCD4',      # Cyan - Secondary accent
    'accent': '#9C27B0',         # Purple - Additional accent
    
    # Status Colors
    'success': '#4CAF50',        # Green - Completed
    'warning': '#FF9800',        # Orange - Warning
    'danger': '#F44336',         # Red - Delete/Error
    'info': '#2196F3',           # Blue - Info
    
    # Background Colors
    'bg_dark': '#1E1E2E',        # Main dark background
    'bg_card': '#2A2A3E',        # Card/panel background
    'bg_hover': '#3A3A4E',       # Hover state
    'bg_input': '#252535',       # Input field background
    
    # Text Colors
    'text_primary': '#FFFFFF',   # Main text
    'text_secondary': '#B0B0C0', # Secondary text
    'text_muted': '#707085',     # Muted text
    
    # Chart Colors (for multi-habit visualizations)
    'chart_colors': [
        '#FF4081', '#00BCD4', '#4CAF50', 
        '#FF9800', '#9C27B0', '#FFEB3B',
        '#E91E63', '#3F51B5', '#009688'
    ]
}

# Habit Settings
HABIT_TYPES = {
    'CHECKBOX': 'checkbox',
    'TIME_BASED': 'time_based'
}

STREAK_RULES = {
    'STRICT': 'strict',           # Miss 1 day = reset to 0
    'FLEXIBLE': 'flexible',       # Miss 1 day = pause (can resume)
    'CUSTOM': 'custom'            # User-defined grace period
}

# Default Habit Settings
DEFAULT_HABIT_COLOR = COLORS['primary']
DEFAULT_HABIT_ICON = 'fire'
DEFAULT_STREAK_RULE = STREAK_RULES['STRICT']
DEFAULT_GRACE_PERIOD = 1  # Days allowed to miss before streak resets

# Email Backup Settings
EMAIL_BACKUP_REMINDER_DAYS = 7  # Remind user every 7 days
AUTO_BACKUP_ENABLED = True

# UI Settings
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 700
CARD_BORDER_RADIUS = 12
ANIMATION_DURATION = 200  # milliseconds

# Time Tracking
TIME_TRACKING_INCREMENT = 5  # minutes
MAX_TIME_PER_SESSION = 240  # 4 hours

# Analytics
ANALYTICS_CACHE_DURATION = 300  # 5 minutes (seconds)
DEFAULT_ANALYTICS_PERIOD = 30  # days