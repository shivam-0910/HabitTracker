"""
Habit Model - Represents a habit with all its properties
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from config.settings import (
    DEFAULT_HABIT_COLOR, DEFAULT_HABIT_ICON, 
    DEFAULT_STREAK_RULE, DEFAULT_GRACE_PERIOD,
    HABIT_TYPES
)


@dataclass
class Habit:
    """Habit data model"""
    
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    type: str = HABIT_TYPES['CHECKBOX']
    target_time: int = 0  # Target in MINUTES (will convert to seconds internally)
    color: str = DEFAULT_HABIT_COLOR
    icon: str = DEFAULT_HABIT_ICON
    streak_rule: str = DEFAULT_STREAK_RULE
    grace_period: int = DEFAULT_GRACE_PERIOD
    created_at: Optional[datetime] = None
    is_active: bool = True
    sort_order: int = 0
    
    # Runtime properties (not stored in DB directly)
    current_streak: int = 0
    longest_streak: int = 0
    completion_rate: float = 0.0
    total_completions: int = 0
    
    def __post_init__(self):
        """Validate habit data after initialization"""
        if not self.name:
            raise ValueError("Habit name cannot be empty")
        
        if self.type not in [HABIT_TYPES['CHECKBOX'], HABIT_TYPES['TIME_BASED']]:
            raise ValueError(f"Invalid habit type: {self.type}")
        
        if self.type == HABIT_TYPES['TIME_BASED'] and self.target_time <= 0:
            raise ValueError("Time-based habits must have a target time > 0")
        
        if self.grace_period < 0:
            raise ValueError("Grace period cannot be negative")
    
    def get_target_seconds(self):
        """Get target time in seconds"""
        return self.target_time * 60
    
    @classmethod
    def from_db_row(cls, row):
        """Create Habit instance from database row"""
        if row is None:
            return None
        
        # Handle created_at - can be string or datetime object
        created_at = row['created_at']
        if created_at:
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)
            elif isinstance(created_at, datetime):
                pass  # Already a datetime object
            else:
                created_at = None
        
        return cls(
            id=row['id'],
            name=row['name'],
            description=row['description'] or "",
            type=row['type'],
            target_time=row['target_time'],
            color=row['color'],
            icon=row['icon'],
            streak_rule=row['streak_rule'],
            grace_period=row['grace_period'],
            created_at=created_at,
            is_active=bool(row['is_active']),
            sort_order=row['sort_order']
        )
    
    def to_dict(self):
        """Convert habit to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'type': self.type,
            'target_time': self.target_time,
            'color': self.color,
            'icon': self.icon,
            'streak_rule': self.streak_rule,
            'grace_period': self.grace_period,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active,
            'sort_order': self.sort_order,
            'current_streak': self.current_streak,
            'longest_streak': self.longest_streak,
            'completion_rate': self.completion_rate,
            'total_completions': self.total_completions
        }
    
    def is_time_based(self):
        """Check if habit is time-based"""
        return self.type == HABIT_TYPES['TIME_BASED']
    
    def is_checkbox(self):
        """Check if habit is checkbox type"""
        return self.type == HABIT_TYPES['CHECKBOX']
    
    def __repr__(self):
        return f"<Habit(id={self.id}, name='{self.name}', type='{self.type}')>"