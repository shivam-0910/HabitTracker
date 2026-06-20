"""
Completion Manager - Handles daily habit check-ins
"""
from typing import List, Optional
from datetime import date
from models.completion import Completion
from database.db_manager import get_db
from utils.date_utils import today, date_range


class CompletionManager:
    """Manages habit completion records"""
    
    def __init__(self):
        self.db = get_db()
    
    def mark_completed(self, habit_id: int, check_date: date = None, 
                      time_spent: int = 0, notes: str = "") -> int:
        """
        Mark habit as completed for a specific date
        time_spent is in SECONDS
        """
        if check_date is None:
            check_date = today()
        
        query = """
            INSERT INTO completions (habit_id, date, completed, time_spent, notes)
            VALUES (?, ?, 1, ?, ?)
            ON CONFLICT(habit_id, date) 
            DO UPDATE SET completed = 1, time_spent = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
        """
        
        params = (habit_id, check_date.isoformat(), time_spent, notes, time_spent, notes)
        return self.db.insert(query, params)
    
    def mark_incomplete(self, habit_id: int, check_date: date = None) -> bool:
        """Mark habit as incomplete"""
        if check_date is None:
            check_date = today()
        
        query = """
            INSERT INTO completions (habit_id, date, completed)
            VALUES (?, ?, 0)
            ON CONFLICT(habit_id, date) 
            DO UPDATE SET completed = 0, updated_at = CURRENT_TIMESTAMP
        """
        
        self.db.execute(query, (habit_id, check_date.isoformat()))
        return True
    
    def update_time_spent(self, habit_id: int, check_date: date, time_spent: int) -> bool:
        """
        Update time spent for time-based habit
        time_spent is in SECONDS
        """
        query = """
            UPDATE completions 
            SET time_spent = ?, updated_at = CURRENT_TIMESTAMP
            WHERE habit_id = ? AND date = ?
        """
        
        self.db.execute(query, (time_spent, habit_id, check_date.isoformat()))
        return True
    
    def get_completion(self, habit_id: int, check_date: date = None) -> Optional[Completion]:
        """Get completion record for specific date"""
        if check_date is None:
            check_date = today()
        
        query = "SELECT * FROM completions WHERE habit_id = ? AND date = ?"
        row = self.db.fetch_one(query, (habit_id, check_date.isoformat()))
        return Completion.from_db_row(row)
    
    def get_completions_for_period(self, habit_id: int, start_date: date, 
                                   end_date: date) -> List[Completion]:
        """Get all completions for a date range"""
        query = """
            SELECT * FROM completions 
            WHERE habit_id = ? AND date BETWEEN ? AND ?
            ORDER BY date DESC
        """
        
        rows = self.db.fetch_all(query, (habit_id, start_date.isoformat(), end_date.isoformat()))
        return [Completion.from_db_row(row) for row in rows]
    
    def get_all_completions_for_habit(self, habit_id: int) -> List[Completion]:
        """Get all completion records for a habit"""
        query = "SELECT * FROM completions WHERE habit_id = ? ORDER BY date DESC"
        rows = self.db.fetch_all(query, (habit_id,))
        return [Completion.from_db_row(row) for row in rows]
    
    def get_today_completions(self) -> List[Completion]:
        """Get all completions for today across all habits"""
        query = "SELECT * FROM completions WHERE date = ?"
        rows = self.db.fetch_all(query, (today().isoformat(),))
        return [Completion.from_db_row(row) for row in rows]
    
    def is_completed(self, habit_id: int, check_date: date = None) -> bool:
        """Check if habit was completed on a specific date"""
        completion = self.get_completion(habit_id, check_date)
        return completion.completed if completion else False
    
    def get_completion_dates(self, habit_id: int) -> List[date]:
        """Get all dates when habit was completed"""
        query = """
            SELECT date FROM completions 
            WHERE habit_id = ? AND completed = 1
            ORDER BY date ASC
        """
        
        rows = self.db.fetch_all(query, (habit_id,))
        dates = []
        for row in rows:
            d = row['date']
            if isinstance(d, str):
                dates.append(date.fromisoformat(d))
            elif isinstance(d, date):
                dates.append(d)
        return dates
    
    def get_total_completions(self, habit_id: int) -> int:
        """Get total number of completions for a habit"""
        query = "SELECT COUNT(*) as count FROM completions WHERE habit_id = ? AND completed = 1"
        result = self.db.fetch_one(query, (habit_id,))
        return result['count'] if result else 0
    
    def delete_completion(self, habit_id: int, check_date: date) -> bool:
        """Delete a completion record"""
        query = "DELETE FROM completions WHERE habit_id = ? AND date = ?"
        self.db.execute(query, (habit_id, check_date.isoformat()))
        return True
    
    def bulk_mark_completed(self, habit_id: int, dates: List[date]) -> bool:
        """Mark habit as completed for multiple dates"""
        query = """
            INSERT INTO completions (habit_id, date, completed)
            VALUES (?, ?, 1)
            ON CONFLICT(habit_id, date) DO UPDATE SET completed = 1
        """
        
        params = [(habit_id, d.isoformat()) for d in dates]
        self.db.execute_many(query, params)
        return True