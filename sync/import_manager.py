"""
Import Manager - Import habits and completions from JSON
"""
import json
from typing import Dict

from models.habit import Habit
from models.completion import Completion
from logic.habit_manager import HabitManager
from logic.completion_manager import CompletionManager
from database.db_manager import get_db


class ImportManager:
    """Manages data import from JSON"""
    
    def __init__(self):
        self.habit_mgr = HabitManager()
        self.completion_mgr = CompletionManager()
        self.db = get_db()
    
    def import_from_json(self, filepath: str, merge: bool = False) -> Dict[str, int]:
        """
        Import data from JSON file
        Args:
            filepath: Path to JSON file
            merge: If True, merge with existing data. If False, replace all data.
        Returns:
            Dictionary with import statistics
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return self.import_from_data(data, merge)
        except Exception as e:
            print(f"Import failed: {e}")
            return {'error': str(e)}
    
    def import_from_json_string(self, json_string: str, merge: bool = False) -> Dict[str, int]:
        """
        Import data from JSON string
        Args:
            json_string: JSON data as string
            merge: If True, merge with existing data. If False, replace all data.
        Returns:
            Dictionary with import statistics
        """
        try:
            data = json.loads(json_string)
            return self.import_from_data(data, merge)
        except Exception as e:
            print(f"Import failed: {e}")
            return {'error': str(e)}
    
    def import_from_data(self, data: Dict, merge: bool = False) -> Dict[str, int]:
        """
        Import data from dictionary
        Args:
            data: Export data dictionary
            merge: If True, merge with existing. If False, replace all.
        Returns:
            Statistics: {habits_imported, completions_imported, habits_updated, etc.}
        """
        stats = {
            'habits_imported': 0,
            'habits_updated': 0,
            'completions_imported': 0,
            'completions_updated': 0
        }
        
        try:
            # If not merging, clear existing data
            if not merge:
                self._clear_all_data()
            
            # Import habits
            habit_id_mapping = {}  # old_id -> new_id
            
            for habit_data in data.get('habits', []):
                old_id = habit_data.get('id')
                
                # Create habit object (without ID for new insert)
                habit = Habit(
                    name=habit_data['name'],
                    description=habit_data.get('description', ''),
                    type=habit_data['type'],
                    target_time=habit_data.get('target_time', 0),
                    color=habit_data.get('color', '#FF4081'),
                    icon=habit_data.get('icon', 'fire'),
                    streak_rule=habit_data.get('streak_rule', 'strict'),
                    grace_period=habit_data.get('grace_period', 1),
                    is_active=habit_data.get('is_active', True),
                    sort_order=habit_data.get('sort_order', 0)
                )
                
                if merge:
                    # Check if habit already exists by name
                    existing = self._find_habit_by_name(habit.name)
                    if existing:
                        # Update existing habit
                        habit.id = existing.id
                        self.habit_mgr.update_habit(habit)
                        habit_id_mapping[old_id] = existing.id
                        stats['habits_updated'] += 1
                    else:
                        # Create new habit
                        new_id = self.habit_mgr.create_habit(habit)
                        habit_id_mapping[old_id] = new_id
                        stats['habits_imported'] += 1
                else:
                    # Create new habit (IDs will be auto-assigned)
                    new_id = self.habit_mgr.create_habit(habit)
                    habit_id_mapping[old_id] = new_id
                    stats['habits_imported'] += 1
            
            # Import completions
            for comp_data in data.get('completions', []):
                old_habit_id = comp_data['habit_id']
                new_habit_id = habit_id_mapping.get(old_habit_id)
                
                if not new_habit_id:
                    continue  # Skip if habit wasn't imported
                
                # Parse date
                from datetime import datetime
                comp_date = datetime.fromisoformat(comp_data['date']).date()
                
                # Check if completion already exists
                existing_comp = self.completion_mgr.get_completion(new_habit_id, comp_date)
                
                if existing_comp and merge:
                    # Update existing
                    self.completion_mgr.mark_completed(
                        new_habit_id,
                        comp_date,
                        time_spent=comp_data.get('time_spent', 0),
                        notes=comp_data.get('notes', '')
                    )
                    stats['completions_updated'] += 1
                else:
                    # Create new
                    if comp_data.get('completed'):
                        self.completion_mgr.mark_completed(
                            new_habit_id,
                            comp_date,
                            time_spent=comp_data.get('time_spent', 0),
                            notes=comp_data.get('notes', '')
                        )
                    else:
                        self.completion_mgr.mark_incomplete(new_habit_id, comp_date)
                    stats['completions_imported'] += 1
            
            return stats
            
        except Exception as e:
            print(f"Import error: {e}")
            import traceback
            traceback.print_exc()
            return {'error': str(e)}
    
    def _clear_all_data(self):
        """Clear all habits and completions (for full replace)"""
        # Delete all completions
        self.db.execute("DELETE FROM completions")
        # Delete all habits
        self.db.execute("DELETE FROM habits")
        # Delete analytics cache
        self.db.execute("DELETE FROM analytics_cache")
        # Reset auto-increment
        self.db.execute("DELETE FROM sqlite_sequence WHERE name IN ('habits', 'completions')")
    
    def _find_habit_by_name(self, name: str):
        """Find existing habit by name"""
        habits = self.habit_mgr.get_all_habits(include_inactive=True)
        for habit in habits:
            if habit.name.lower() == name.lower():
                return habit
        return None