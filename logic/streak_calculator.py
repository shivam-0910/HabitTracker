"""
Streak Calculator - Calculates streaks with custom rules support
"""
from datetime import date, timedelta
from typing import List, Tuple
from models.habit import Habit
from logic.completion_manager import CompletionManager
from utils.date_utils import today, yesterday, is_consecutive
from config.settings import STREAK_RULES


class StreakCalculator:
    """Calculates and manages habit streaks"""
    
    def __init__(self):
        self.completion_mgr = CompletionManager()
    
    def calculate_current_streak(self, habit: Habit) -> int:
        """
        Calculate current active streak for a habit
        Supports: strict, flexible, and custom rules
        """
        completed_dates = self.completion_mgr.get_completion_dates(habit.id)
        
        if not completed_dates:
            return 0
        
        # Sort dates in descending order (most recent first)
        completed_dates.sort(reverse=True)
        
        # Apply streak rule
        if habit.streak_rule == STREAK_RULES['STRICT']:
            return self._calculate_strict_streak(completed_dates)
        
        elif habit.streak_rule == STREAK_RULES['FLEXIBLE']:
            return self._calculate_flexible_streak(completed_dates)
        
        elif habit.streak_rule == STREAK_RULES['CUSTOM']:
            return self._calculate_custom_streak(completed_dates, habit.grace_period)
        
        return 0
    
    def _calculate_strict_streak(self, completed_dates: List[date]) -> int:
        """
        Strict rule: Miss one day = streak resets to 0
        Only counts consecutive days backward from today or yesterday
        """
        if not completed_dates:
            return 0
        
        current_date = today()
        most_recent = completed_dates[0]
        
        # If not completed today or yesterday, streak is broken
        if most_recent != current_date and most_recent != yesterday():
            return 0
        
        # Start counting from most recent completion
        streak = 0
        expected_date = most_recent
        
        for completed_date in completed_dates:
            if completed_date == expected_date:
                streak += 1
                expected_date -= timedelta(days=1)
            else:
                break
        
        return streak
    
    def _calculate_flexible_streak(self, completed_dates: List[date]) -> int:
        """
        Flexible rule: Allows 1-day gaps (streak pauses but doesn't reset)
        Example: Complete Mon, Tue, skip Wed, complete Thu = 3-day streak
        """
        if not completed_dates:
            return 0
        
        current_date = today()
        most_recent = completed_dates[0]
        
        # Allow up to 2 days gap from today
        days_since_last = (current_date - most_recent).days
        if days_since_last > 2:
            return 0
        
        streak = 0
        expected_date = most_recent
        
        for completed_date in completed_dates:
            gap = (expected_date - completed_date).days
            
            if gap == 0:
                # Same date (expected)
                streak += 1
                expected_date -= timedelta(days=1)
            elif gap == 1:
                # 1-day gap allowed (skip the missed day)
                expected_date = completed_date - timedelta(days=1)
                streak += 1
            else:
                # Gap too large, streak ends
                break
        
        return streak
    
    def _calculate_custom_streak(self, completed_dates: List[date], grace_period: int) -> int:
        """
        Custom rule: User-defined grace period
        Allows up to 'grace_period' missed days before streak resets
        """
        if not completed_dates:
            return 0
        
        current_date = today()
        most_recent = completed_dates[0]
        
        # Check if within grace period from today
        days_since_last = (current_date - most_recent).days
        if days_since_last > grace_period + 1:
            return 0
        
        streak = 0
        expected_date = most_recent
        
        for completed_date in completed_dates:
            gap = (expected_date - completed_date).days
            
            if gap <= grace_period:
                # Within grace period
                streak += 1
                expected_date = completed_date - timedelta(days=1)
            else:
                # Gap exceeds grace period
                break
        
        return streak
    
    def calculate_longest_streak(self, habit: Habit) -> int:
        """
        Calculate the longest streak ever achieved for this habit
        Uses the same rule as current streak calculation
        """
        completed_dates = self.completion_mgr.get_completion_dates(habit.id)
        
        if not completed_dates:
            return 0
        
        completed_dates.sort()
        
        max_streak = 0
        current_streak = 1
        
        for i in range(1, len(completed_dates)):
            prev_date = completed_dates[i - 1]
            curr_date = completed_dates[i]
            
            gap = (curr_date - prev_date).days
            
            # Apply rule-specific gap tolerance
            if habit.streak_rule == STREAK_RULES['STRICT']:
                max_gap = 1
            elif habit.streak_rule == STREAK_RULES['FLEXIBLE']:
                max_gap = 2
            else:  # CUSTOM
                max_gap = habit.grace_period + 1
            
            if gap <= max_gap:
                current_streak += 1
            else:
                max_streak = max(max_streak, current_streak)
                current_streak = 1
        
        max_streak = max(max_streak, current_streak)
        return max_streak
    
    def get_streak_status(self, habit: Habit) -> dict:
        """
        Get complete streak information for a habit
        Returns: {current, longest, is_active, days_to_break, completion_rate}
        """
        current_streak = self.calculate_current_streak(habit)
        longest_streak = self.calculate_longest_streak(habit)
        
        # Check if streak is active (completed today or within grace period)
        last_completion_date = self._get_last_completion_date(habit.id)
        is_active = False
        days_to_break = 0
        
        if last_completion_date:
            days_since = (today() - last_completion_date).days
            
            if habit.streak_rule == STREAK_RULES['STRICT']:
                is_active = days_since <= 1
                days_to_break = max(0, 1 - days_since)
            elif habit.streak_rule == STREAK_RULES['FLEXIBLE']:
                is_active = days_since <= 2
                days_to_break = max(0, 2 - days_since)
            else:  # CUSTOM
                is_active = days_since <= habit.grace_period + 1
                days_to_break = max(0, habit.grace_period + 1 - days_since)
        
        # Calculate completion rate (last 30 days)
        completion_rate = self._calculate_completion_rate(habit.id, 30)
        
        return {
            'current_streak': current_streak,
            'longest_streak': longest_streak,
            'is_active': is_active,
            'days_to_break': days_to_break,
            'completion_rate': completion_rate,
            'last_completion': last_completion_date
        }
    
    def _get_last_completion_date(self, habit_id: int) -> date:
        """Get the most recent completion date"""
        dates = self.completion_mgr.get_completion_dates(habit_id)
        return dates[-1] if dates else None
    
    def _calculate_completion_rate(self, habit_id: int, days: int) -> float:
        """Calculate completion rate over last N days"""
        from utils.date_utils import days_ago
        
        start_date = days_ago(days - 1)
        end_date = today()
        
        completions = self.completion_mgr.get_completions_for_period(
            habit_id, start_date, end_date
        )
        
        completed_count = sum(1 for c in completions if c.completed)
        return (completed_count / days) * 100 if days > 0 else 0.0