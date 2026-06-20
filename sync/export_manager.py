"""
Export Manager - Export habits and completions to JSON
"""
import json
from datetime import datetime
from typing import Dict, List

from logic.habit_manager import HabitManager
from logic.completion_manager import CompletionManager
from config.settings import APP_NAME, APP_VERSION


class ExportManager:
    """Manages data export to JSON"""
    
    def __init__(self):
        self.habit_mgr = HabitManager()
        self.completion_mgr = CompletionManager()
    
    def export_all_data(self) -> Dict:
        """
        Export all habits and completions to dictionary
        Returns: Dictionary ready for JSON serialization
        """
        # Get all habits
        habits = self.habit_mgr.get_all_habits(include_inactive=True)
        
        # Export habits
        habits_data = []
        completions_data = []
        
        for habit in habits:
            # Export habit
            habit_dict = habit.to_dict()
            habits_data.append(habit_dict)
            
            # Export all completions for this habit
            completions = self.completion_mgr.get_all_completions_for_habit(habit.id)
            for completion in completions:
                comp_dict = completion.to_dict()
                completions_data.append(comp_dict)
        
        # Create export structure
        export_data = {
            'metadata': {
                'app_name': APP_NAME,
                'app_version': APP_VERSION,
                'export_date': datetime.now().isoformat(),
                'total_habits': len(habits_data),
                'total_completions': len(completions_data)
            },
            'habits': habits_data,
            'completions': completions_data
        }
        
        return export_data
    
    def export_to_json(self, filepath: str) -> bool:
        """
        Export data to JSON file
        Args:
            filepath: Path to save JSON file
        Returns:
            True if successful, False otherwise
        """
        try:
            data = self.export_all_data()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Export failed: {e}")
            return False
    
    def export_to_json_string(self) -> str:
        """
        Export data to JSON string
        Returns:
            JSON string
        """
        data = self.export_all_data()
        return json.dumps(data, indent=2, ensure_ascii=False)