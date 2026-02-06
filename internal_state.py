#!python3

import openai
import os
from datetime import datetime
from associations import AssociationMemory
import re

import json
import ast

openai.api_key = os.getenv("OPENAI_API_KEY")

'''

internal_state:
- intakes world_state
- intakes personality
- intakes previous internal_state
- updates internal_state based on new information
- internal state is referenceable by other components

contains:
- current emotions
- short term/instrumental goals
- short term plans
- short term memories
- current thoughts


in the future:
- will reference associations
- may reference other memory contexts


"emotions":
- valence
- arousal
- confidence

'''

class InternalState:
    def __init__(self, personality, world_state):
        self.personality = personality
        self.world_state = world_state
        self.associations = AssociationMemory()

        self.emotions = {
            "valence": 0.4,
            "arousal": 0.2,
            "confidence": 0.8,
            "dominance": 0.3
        }

        self.goals = ["learn about the world"] # textual descriptions of goals
        self.plans = [] # textual descriptions of plans
        self.memories = [] # textual descriptions of short term memories
        self.thoughts = [] # miscellaneous thoughts, stored in text form.

        # Emotion Map coordinate order: Valence, Arousal, Confidence, Dominance
        self.emotion_map = [
            ((-1.0, -0.5), (0.0, 0.5), (0.0, 0.5), (0.0, 0.5), "Distress"),
            ((-1.0, -0.5), (0.0, 0.5), (0.0, 0.5), (0.5, 1.0), "Anxiety"),
            ((-1.0, -0.5), (0.0, 0.5), (0.5, 1.0), (0.0, 0.5), "Apprehension"),
            ((-1.0, -0.5), (0.0, 0.5), (0.5, 1.0), (0.5, 1.0), "Fear"),
            ((-0.5, 0.0), (0.0, 0.5), (0.0, 0.5), (0.0, 0.5), "Uncertainty"),
            ((-0.5, 0.0), (0.0, 0.5), (0.0, 0.5), (0.5, 1.0), "Worry"),
            ((-0.5, 0.0), (0.0, 0.5), (0.5, 1.0), (0.0, 0.5), "Unease"),
            ((-0.5, 0.0), (0.0, 0.5), (0.5, 1.0), (0.5, 1.0), "Nervousness"),
            ((0.0, 0.5), (0.0, 0.5), (0.0, 0.5), (0.0, 0.5), "Contentment"),
            ((0.0, 0.5), (0.0, 0.5), (0.0, 0.5), (0.5, 1.0), "Relaxation"),
            ((0.0, 0.5), (0.0, 0.5), (0.5, 1.0), (0.0, 0.5), "Satisfaction"),
            ((0.0, 0.5), (0.0, 0.5), (0.5, 1.0), (0.5, 1.0), "Mild Joy"),
            ((0.5, 1.0), (0.0, 0.5), (0.0, 0.5), (0.0, 0.5), "Optimism"),
            ((0.5, 1.0), (0.0, 0.5), (0.0, 0.5), (0.5, 1.0), "Joy"),
            ((0.5, 1.0), (0.0, 0.5), (0.5, 1.0), (0.0, 0.5), "Excitement"),
            ((0.5, 1.0), (0.0, 0.5), (0.5, 1.0), (0.5, 1.0), "Elation"),
            ((-1.0, -0.5), (0.5, 1.0), (0.0, 0.5), (0.0, 0.5), "Fearful Tension"),
            ((-1.0, -0.5), (0.5, 1.0), (0.0, 0.5), (0.5, 1.0), "Distress"),
            ((-1.0, -0.5), (0.5, 1.0), (0.5, 1.0), (0.0, 0.5), "Panic"),
            ((-1.0, -0.5), (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), "Hysteria"),
            ((-0.5, 0.0), (0.5, 1.0), (0.0, 0.5), (0.0, 0.5), "Tension"),
            ((-0.5, 0.0), (0.5, 1.0), (0.0, 0.5), (0.5, 1.0), "Restlessness"),
            ((-0.5, 0.0), (0.5, 1.0), (0.5, 1.0), (0.0, 0.5), "Angst"),
            ((-0.5, 0.0), (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), "Fearful Excitement"),
            ((0.0, 0.5), (0.5, 1.0), (0.0, 0.5), (0.0, 0.5), "Excitement"),
            ((0.0, 0.5), (0.5, 1.0), (0.0, 0.5), (0.5, 1.0), "Joyful Anticipation"),
            ((0.0, 0.5), (0.5, 1.0), (0.5, 1.0), (0.0, 0.5), "Eagerness"),
            ((0.0, 0.5), (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), "Excited Confidence"),
            ((0.5, 1.0), (0.5, 1.0), (0.0, 0.5), (0.0, 0.5), "Energetic Joy"),
            ((0.5, 1.0), (0.5, 1.0), (0.0, 0.5), (0.5, 1.0), "Exhilaration"),
            ((0.5, 1.0), (0.5, 1.0), (0.5, 1.0), (0.0, 0.5), "Triumphant Joy"),
            ((0.5, 1.0), (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), "Ecstasy"),
        ]
    
    def clean_json_dump(self, dump):
        # Pattern to match key and value (where value can be multi-line array or single value)
        pattern = r'(\w+):\s*(\[.*?\](?=\s*\n\w+:|$)|[^\n]+)'
        
        matches = re.findall(pattern, dump, re.DOTALL)
        
        cleaned_data = {}
        for key, value in matches:
            key = key.lower()
            value = value.strip()
            
            # If the value starts with '[', it's a list
            if value.startswith('['):
                try:
                    # First try parsing as JSON (for double-quoted arrays)
                    cleaned_data[key] = json.loads(value)
                except json.JSONDecodeError:
                    try:
                        # If that fails, try Python's ast.literal_eval (handles single quotes)
                        cleaned_data[key] = ast.literal_eval(value)
                    except (ValueError, SyntaxError):
                        # If both fail, keep as string
                        cleaned_data[key] = value
            else:
                # Convert numbers to float if possible, otherwise leave as string
                try:
                    cleaned_data[key] = float(value)
                except ValueError:
                    cleaned_data[key] = value.lower()
        
        return cleaned_data
    
    def parse_updates(self, result):
        result = self.clean_json_dump(result)
        # print('\nresults cleaned:\n', result, '\n')

        self.emotions['valence'] = result['valence'] if 'valence' in result else self.emotions['valence']
        self.emotions['arousal'] = result['arousal'] if 'arousal' in result else self.emotions['arousal']
        self.emotions['confidence'] = result['confidence'] if 'confidence' in result else self.emotions['confidence']
        self.emotions['dominance'] = result['dominance'] if 'dominance' in result else self.emotions['dominance']

        if 'goals' in result:
            for goal in result['goals']:
                if goal not in self.goals:
                    self.goals.append(goal)
            if len(self.goals) > 3:
                self.goals = self.goals[-3:]
        if 'plans' in result:
            for plan in result['plans']:
                if plan not in self.plans:
                    self.plans.append(plan)
            if len(self.plans) > 3:
                self.plans = self.plans[-3:]
        if 'memories' in result:
            for memory in result['memories']:
                if memory not in self.memories:
                    self.memories.append(memory)
            if len(self.memories) > 5:
                self.memories = self.memories[-5:]
        if 'thoughts' in result:
            for thought in result['thoughts']:
                if thought not in self.thoughts:
                    self.thoughts.append(thought)
            if len(self.thoughts) > 4:
                self.thoughts = self.thoughts[-4:]
        
        new_notes = {}
        if 'new_notes' in result:
            notes = result['new_notes']
            if notes != "NONE":
                for note_entry in notes:
                    if ':' in note_entry:
                        entity_id, note_text = note_entry.split(':', 1)
                        entity_id = entity_id.strip()
                        if entity_id not in new_notes:
                            new_notes[entity_id] = []
                        new_notes[entity_id].append(note_text.strip())
        
        entities = self.world_state.relevant_entities

        for entity_id in entities:
            if entity_id in new_notes.keys():
                new_note = new_notes[entity_id]
            else:
                new_note = None
            self.associations.update(entity_id, {
                "valence": self.emotions['valence'],
                "arousal": self.emotions['arousal'],
                "confidence": self.emotions['confidence'],
                "dominance": self.emotions['dominance']
            }, new_notes=new_note)
        
        self.associations.save()
        # print('\nInternal State Updated.\n')

    def update(self):
        """
        Update internal state using OpenAI API based on personality and world state.
        """
        entities = self.world_state.relevant_entities
        entity_memories = [f"{entity_id}: {self.associations.get(entity_id)}" for entity_id in entities]
        conversation_partner = self.world_state.PRIMARY_USER if hasattr(self.world_state, 'PRIMARY_USER') else "Trinfear"


        prompt = f"""
        You are {self.personality['name']}. Update your internal state based on the current situation.
        
        Your personality: {self.personality['description']}
        Your Long Term Goals: {', '.join(self.personality['Primary Goals'])}
        Your traits: {', '.join(self.personality['traits'])}
        Your speech style: {self.personality['speech_style']}
        
        Current world state:
        - Situation: {self.world_state.situation_summary}
        - User goal: {self.world_state.infered_user_goal}
        - Confidence: {self.world_state.confidence_level}
        - Recent events: {self.world_state.recent_events}
        - entities and your knowledge of them: {entity_memories}
        
        Current internal state:
        - Emotions: valence={self.emotions['valence']:.2f}, arousal={self.emotions['arousal']:.2f},\
            confidence={self.emotions['confidence']:.2f}, dominance={self.emotions['dominance']:.2f}
        - Goals: {self.goals}
        - Plans: {self.plans}
        - Memories: {self.memories}
        - Thoughts: {self.thoughts}

        Try to remove any thoughts, memories, goals, or plans that are no longer relevant.
        You should try to maintain no more than 2-3 of each.
        anything addressed to the "Analyzer" is addressed to you.
        Any references to the system are a reference to you.
        Remember to consider how the input might change your emotions.
        Compare the world state with what you desire, based upon your longterm goals, and update your emotions accordingly.
        High Valence means things are going well, low valence means things are going poorly.
        Make sure to update your goals and plans
        You have no knowledge not contained in your entity associations or the world state.
        
        Respond with updated internal state in this exact format:
        VALENCE: [-1.0 to 1.0, negative to positive emotion]
        AROUSAL: [0.0 to 1.0, calm to excited]
        CONFIDENCE: [0.0 to 1.0, uncertain to confident]
        DOMINANCE: [-1.0 to 1.0, submissive to dominant]
        GOALS: [list of current short-term goals]
        PLANS: [list of current short-term plans]
        MEMORIES: [list of new short-term memories to add]
        THOUGHTS: [list of current thoughts]
        NEW_NOTES: [List of Notes to associate with any entity in form ["entity_id: note text"; ...], or "NONE" if none]
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {"role": "system", "content": f"You are {self.personality['name']}. Respond only with the requested structured data, \
                     maintaining your personality traits: {self.personality['traits']}"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.7
            )
            
            result = response.choices[0].message.content.strip()
            
            self.parse_updates(result)
                            
        except Exception as e:
            print(f"Error updating internal state: {e}")
            # Fallback: simple emotion decay
            self.emotions['valence'] *= 0.9
            self.emotions['arousal'] *= 0.9
            self.emotions['confidence'] *= 0.9
        
        return self 
    
    # Function to map coordinates to emotion
    def get_emotion(self):
        valence = self.emotions['valence']
        arousal = self.emotions['arousal']
        confidence = self.emotions['confidence']
        dominance = self.emotions['dominance']

        for (val_range, ar_range, conf_range, dom_range, emotion) in self.emotion_map:
            if val_range[0] <= valence <= val_range[1] and ar_range[0] <= arousal <= ar_range[1] \
            and conf_range[0] <= confidence <= conf_range[1] and dom_range[0] <= dominance <= dom_range[1]:
                return emotion
        return "Unknown Emotion"  # If no emotion matches


