#!python3

import openai
import os
from datetime import datetime

'''

world_state:
- intakes text input
- intakes previous world_state
- updates world_state based on new information

world state information:
- situation summary
- list of relevant entities or artifacts
- summary of recent events (with some degree of timeline to highlight more recent or distant events)
- infered_user_goal/intent/expectations
- What is incomplete, unanswered, or pending?
- level of confidence in information, or any uncertainty flags

world_state will be stored primarily as text
world_state and new text input will be processed by an LLM to update the world_state
world_state is neutral, descriptive, and factual
world_state may contain estimates, but never preferences

'''

openai.api_key = os.getenv("OPENAI_API_KEY")

class WorldState:
    def __init__(self):
        self.situation_summary = ""
        self.relevant_entities = []
        self.recent_events = []
        self.infered_user_goal = ""
        self.incomplete_items = []
        self.confidence_level = 0.0
        self.primary_user = "Trinfear"  # Default primary user name
    
    def update(self, new_input, previous_state):
        """
        Update world state with new input using OpenAI API.


        removed from world state:
        
        - Incomplete items: {self.incomplete_items}
        
        ENTITIES: [list of relevant entities mentioned]
        INCOMPLETE_ITEMS: [list of unanswered questions or pending items]

        """
        prompt = f"""
        You are a neutral, factual world state analyzer. Update the world state based on new user input.
        
        Previous world state:
        - Situation summary: {self.situation_summary}
        - Recent events: {self.recent_events}
        - User goal: {self.infered_user_goal}
        - Confidence level: {self.confidence_level:.2f}
        - Relevant entities: {self.relevant_entities}
        
        New user input: "{new_input}"
        
        Analyze and provide updated world state in this exact format:
        SITUATION_SUMMARY: [brief factual summary]
        RECENT_EVENTS: [list of recent events with timestamps]
        USER_GOAL: [inferred user goal/intent]
        CONFIDENCE: [0.0-1.0 confidence level]
        ENTITIES: [list of relevant entities which may be in the scene]
        PRIMARY_USER: [Trinfear, unless otherwise specified. Keep consistent unless told it has changed.]

        NOTES: User is named Trinfear, and should be recorded as such in the world state.
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {"role": "system", "content": "You are a neutral world state analyzer. Respond only with the requested structured data."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse the structured response
            for line in result.split('\n'):
                if line.startswith('SITUATION_SUMMARY:'):
                    self.situation_summary = line.replace('SITUATION_SUMMARY:', '').strip()
                elif line.startswith('RECENT_EVENTS:'):
                    events = line.replace('RECENT_EVENTS:', '').strip()
                    if events:
                        self.recent_events.append(events)
                        if len(self.recent_events) > 5:
                            self.recent_events = self.recent_events[-5:]
                elif line.startswith('USER_GOAL:'):
                    self.infered_user_goal = line.replace('USER_GOAL:', '').strip()
                elif line.startswith('INCOMPLETE_ITEMS:'):
                    items = line.replace('INCOMPLETE_ITEMS:', '').strip()
                    if items and items not in self.incomplete_items:
                        self.incomplete_items.append(items)
                elif line.startswith('CONFIDENCE:'):
                    try:
                        self.confidence_level = float(line.replace('CONFIDENCE:', '').strip())
                    except ValueError:
                        self.confidence_level = 0.5
                elif line.startswith('ENTITIES:'):
                    entities = line.replace('ENTITIES:', '').strip()
                    if entities:
                        self.relevant_entities.extend([e.strip() for e in entities.split(',')])
                        self.relevant_entities = list(set(self.relevant_entities))[-10:]  # Keep last 10 unique
                elif line.startswith('PRIMARY_USER:'):
                    user = line.replace('PRIMARY_USER:', '').strip()
                    if user:
                        self.primary_user = user
                        
        except Exception as e:
            print(f"Error updating world state: {e}")
            # Fallback to simple update
            if self.situation_summary:
                self.situation_summary += f"\nUser: {new_input}"
            else:
                self.situation_summary = f"User: {new_input}"
            self.confidence_level = 0.3
        
        return self
    
