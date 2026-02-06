#!python3

import json
import os
from datetime import datetime
import re


class AssociationMemory:
    def __init__(self, persist=True):
        self.db = {}
        self.persist = persist
        self.associations_file = "saves\\associations_db.json"
    
    def normalize_entity_name(self, name):
        # Remove any surrounding quotes or brackets, convert to all lower case
        name = re.sub(r'^[\[\]\"\\]+|[\[\]\"\\]+$', '', name)
        return name.lower()

    def generate_new(self, entity_id):
        """Generate a new association entry for a given entity"""
        entity_id = self.normalize_entity_name(entity_id)
        expected_delta = {
            "valence": 0.0,
            "arousal": 0.0,
            "confidence": -0.2,  # new entities make you less confident and dominant until you learn more about them
            "dominance": -0.2
        }
        
        self.db[entity_id] = {
            "expected_delta": expected_delta,
            "confidence": 0.1,
            "n": 0,
            "Notes": ["I've never seen this before!"]
        }

    def get(self, entity_id):
        entity_id = self.normalize_entity_name(entity_id)
        if entity_id not in self.db:
            self.generate_new(entity_id)
        return self.db[entity_id]
    
    def calc_new_value(self, old_value, new_value):

        if new_value > 0.0 and new_value < 0.5:
            return min(0.6, old_value + (0.01 * new_value)) # All posotive interactions increase value up to a point
        elif new_value >= 0.5:
            return min(1.0, old_value + (0.02 * new_value)) # Strongly positive interactions increase value more, and without cap
        elif new_value < 0.0 and new_value > -0.5:
            return max(-0.6, old_value + (0.01 * new_value)) # All negative interactions decrease value down to a point
        else: # new_value <= -0.5
            return max(-1.0, old_value + (0.02 * new_value)) # Strongly negative interactions decrease value more, and without cap
    
    def update(self, entity_id, observed_delta, new_notes=None):
        entity_id = self.normalize_entity_name(entity_id)
        association = self.get(entity_id)
        # Update expected delta using running average
        for key in observed_delta:
            old_value = association["expected_delta"].get(key, 0.0)
            new_value = self.calc_new_value(old_value, observed_delta[key])
            association["expected_delta"][key] = new_value
        
        # Update confidence
        association["confidence"] = min(1.0, association["confidence"] + 0.05)
        
        # Increment count
        association["n"] += 1

        # Add new note if provided
        if new_notes:
            print(new_notes)
            for note in new_notes:
                print(f"Adding note to {entity_id}: {note}")
                association["Notes"].append(note)\
        
        # TODO: If enough notes or confidence, remove default "I've never seen this before!" note

        self.db[entity_id] = association

    
    def save(self):
        """Save associations to persistent storage"""
        if self.persist:
            try:
                with open(self.associations_file, 'w') as f:
                    json.dump(self.db, f, indent=2)
                print(f"Saved {len(self.db)} entity associations")
            except Exception as e:
                print(f"Error saving associations: {e}")
    
    def load(self):
        """Load associations from persistent storage"""
        try:
            if os.path.exists(self.associations_file):
                with open(self.associations_file, 'r') as f:
                    associations_db = json.load(f)
                print(f"Loaded {len(associations_db)} entity associations")
                self.db = associations_db
            else:
                print("No associations file found, starting fresh")
        except Exception as e:
            print(f"Error loading associations: {e}")