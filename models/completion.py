"""
Completion Model - Represents a daily habit completion record
"""
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Completion:
    """Daily completion record for a habit"""
    
    id: Optional[int] = None
    habit_id: int = 0
    date: date = None
    completed: bool = False
    time_spent: int = 0  # SECONDS (not minutes!)
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate completion data"""
        if self.habit_id <= 0:
            raise ValueError("Invalid habit_id")
        
        if self.date is None:
            self.date = date.today()
        
        if self.time_spent < 0:
            raise ValueError("Time spent cannot be negative")
    
    def get_time_minutes(self):
        """Get time spent in minutes (for display)"""
        return self.time_spent // 60
    
    def get_time_formatted(self):
        """Get formatted time MM:SS"""
        minutes = self.time_spent // 60
        seconds = self.time_spent % 60
        return f"{minutes:02d}:{seconds:02d}"
    
    @classmethod
    def from_db_row(cls, row):
        """Create Completion instance from database row"""
        if row is None:
            return None
        
        # Parse date - can be string or date object
        completion_date = row['date']
        if isinstance(completion_date, str):
            completion_date = datetime.strptime(completion_date, '%Y-%m-%d').date()
        elif isinstance(completion_date, date):
            pass  # Already a date object
        
        # Handle created_at and updated_at
        created_at = row['created_at']
        if created_at and isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        updated_at = row['updated_at']
        if updated_at and isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)
        
        return cls(
            id=row['id'],
            habit_id=row['habit_id'],
            date=completion_date,
            completed=bool(row['completed']),
            time_spent=row['time_spent'],
            notes=row['notes'] or "",
            created_at=created_at if isinstance(created_at, datetime) else None,
            updated_at=updated_at if isinstance(updated_at, datetime) else None
        )
    
    def to_dict(self):
        """Convert completion to dictionary"""
        return {
            'id': self.id,
            'habit_id': self.habit_id,
            'date': self.date.isoformat() if self.date else None,
            'completed': self.completed,
            'time_spent': self.time_spent,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def is_completed(self):
        """Check if habit was completed on this day"""
        return self.completed
    
    def get_progress_percentage(self, target_time):
        """Calculate progress percentage for time-based habits"""
        if target_time <= 0:
            return 0.0
        return min(100.0, (self.time_spent / target_time) * 100)
    
    def __repr__(self):
        return f"<Completion(habit_id={self.habit_id}, date={self.date}, completed={self.completed})>"