#!python3

import json
import os
from datetime import datetime

'''

Save/load
saves world_state, internal_state
loads them back in

'''


class SaveLoad:
    def __init__(self, save_dir="saves"):
        self.save_dir = save_dir
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
    
    def save(self, world_state, internal_state, filename=None):
        """
        Save world_state and internal_state to JSON file.
        """
        if filename is None:
            filename = f"saves\save_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # filepath = os.path.join(self.save_dir, filename)
        filepath = filename
        
        save_data = {
            "timestamp": datetime.now().isoformat(),
            "world_state": {
                "situation_summary": world_state.situation_summary,
                # "relevant_entities": world_state.relevant_entities,
                "recent_events": world_state.recent_events,
                "infered_user_goal": world_state.infered_user_goal,
                # "incomplete_items": world_state.incomplete_items,
                "confidence_level": world_state.confidence_level
            },
            "internal_state": {
                "emotions": internal_state.emotions,
                "goals": internal_state.goals,
                "plans": internal_state.plans,
                "memories": internal_state.memories,
                "thoughts": internal_state.thoughts
            }
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
            print(f"Saved state to {filepath}")
            return filepath
        except Exception as e:
            print(f"Error saving state: {e}")
            return None
    
    def load(self, filename):
        """
        Load world_state and internal_state from JSON file.
        Returns tuple of (world_state_data, internal_state_data)
        """
        # filepath = os.path.join(self.save_dir, filename)
        filepath = filename
        
        if not os.path.exists(filepath):
            print(f"Save file {filepath} not found")
            return None, None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            world_state_data = save_data.get("world_state", {})
            internal_state_data = save_data.get("internal_state", {})
            
            print(f"Loaded state from {filepath}")
            return world_state_data, internal_state_data
            
        except Exception as e:
            print(f"Error loading state: {e}")
            return None, None
    
    def list_saves(self):
        """
        List all available save files.
        """
        if not os.path.exists(self.save_dir):
            return []
        
        saves = []
        for filename in os.listdir(self.save_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.save_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    saves.append({
                        "filename": filename,
                        "timestamp": data.get("timestamp", "Unknown"),
                        "summary": data.get("world_state", {}).get("situation_summary", "")[:50] + "..."
                    })
                except:
                    saves.append({
                        "filename": filename,
                        "timestamp": "Unknown",
                        "summary": "Error reading file"
                    })
        
        return sorted(saves, key=lambda x: x["timestamp"], reverse=True)
