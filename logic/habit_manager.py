"""
Habit Manager - CRUD operations for habits
"""
from typing import List, Optional
from models.habit import Habit
from database.db_manager import get_db
from config.settings import HABIT_TYPES


class HabitManager:
    """Manages habit CRUD operations"""
    
    def __init__(self):
        self.db = get_db()
    
    def create_habit(self, habit: Habit) -> int:
        """Create a new habit and return its ID"""
        query = """
            INSERT INTO habits (
                name, description, type, target_time, color, icon,
                streak_rule, grace_period, sort_order
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        # Get max sort_order for new habit
        max_order = self.db.fetch_one("SELECT MAX(sort_order) as max FROM habits")
        sort_order = (max_order['max'] or 0) + 1 if max_order else 0
        
        params = (
            habit.name,
            habit.description,
            habit.type,
            habit.target_time,
            habit.color,
            habit.icon,
            habit.streak_rule,
            habit.grace_period,
            sort_order
        )
        
        habit_id = self.db.insert(query, params)
        
        # Initialize analytics cache
        self._init_analytics_cache(habit_id)
        
        return habit_id
    
    def get_habit(self, habit_id: int) -> Optional[Habit]:
        """Get habit by ID"""
        query = "SELECT * FROM habits WHERE id = ?"
        row = self.db.fetch_one(query, (habit_id,))
        return Habit.from_db_row(row)
    
    def get_all_habits(self, include_inactive: bool = False) -> List[Habit]:
        """Get all habits ordered by sort_order"""
        if include_inactive:
            query = "SELECT * FROM habits ORDER BY sort_order, created_at DESC"
        else:
            query = "SELECT * FROM habits WHERE is_active = 1 ORDER BY sort_order, created_at DESC"
        
        rows = self.db.fetch_all(query)
        return [Habit.from_db_row(row) for row in rows]
    
    def update_habit(self, habit: Habit) -> bool:
        """Update existing habit"""
        query = """
            UPDATE habits SET
                name = ?,
                description = ?,
                type = ?,
                target_time = ?,
                color = ?,
                icon = ?,
                streak_rule = ?,
                grace_period = ?,
                is_active = ?
            WHERE id = ?
        """
        
        params = (
            habit.name,
            habit.description,
            habit.type,
            habit.target_time,
            habit.color,
            habit.icon,
            habit.streak_rule,
            habit.grace_period,
            habit.is_active,
            habit.id
        )
        
        self.db.execute(query, params)
        return True
    
    def delete_habit(self, habit_id: int) -> bool:
        """Delete habit (soft delete by default)"""
        # Soft delete - just mark as inactive
        query = "UPDATE habits SET is_active = 0 WHERE id = ?"
        self.db.execute(query, (habit_id,))
        return True
    
    def hard_delete_habit(self, habit_id: int) -> bool:
        """Permanently delete habit and all its data"""
        # This will cascade delete completions due to foreign key
        query = "DELETE FROM habits WHERE id = ?"
        self.db.execute(query, (habit_id,))
        return True
    
    def reorder_habits(self, habit_ids: List[int]) -> bool:
        """Update sort order for habits"""
        query = "UPDATE habits SET sort_order = ? WHERE id = ?"
        params = [(i, habit_id) for i, habit_id in enumerate(habit_ids)]
        self.db.execute_many(query, params)
        return True
    
    def get_habits_by_type(self, habit_type: str) -> List[Habit]:
        """Get habits filtered by type"""
        query = "SELECT * FROM habits WHERE type = ? AND is_active = 1 ORDER BY sort_order"
        rows = self.db.fetch_all(query, (habit_type,))
        return [Habit.from_db_row(row) for row in rows]
    
    def search_habits(self, search_term: str) -> List[Habit]:
        """Search habits by name or description"""
        query = """
            SELECT * FROM habits 
            WHERE (name LIKE ? OR description LIKE ?) AND is_active = 1
            ORDER BY sort_order
        """
        search_pattern = f"%{search_term}%"
        rows = self.db.fetch_all(query, (search_pattern, search_pattern))
        return [Habit.from_db_row(row) for row in rows]
    
    def get_habit_count(self) -> int:
        """Get total number of active habits"""
        result = self.db.fetch_one("SELECT COUNT(*) as count FROM habits WHERE is_active = 1")
        return result['count'] if result else 0
    
    def _init_analytics_cache(self, habit_id: int):
        """Initialize analytics cache for new habit"""
        query = """
            INSERT INTO analytics_cache (habit_id)
            VALUES (?)
        """
        self.db.execute(query, (habit_id,))