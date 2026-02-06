#!python3

import os
from world_state import WorldState
from internal_state import InternalState
from response_intent import ResponseIntent
from response_generator import ResponseGenerator
from dashboard import Dashboard
from save_load import SaveLoad
from TTS import TTS

from logger import Logger
import time
from animation_controller import Animator


class Controller:
    def __init__(self, personality):
        self.personality = personality
        self.world_state = WorldState()
        self.internal_state = InternalState(personality, self.world_state)
        self.response_intent = ResponseIntent(self.internal_state, personality)
        self.response_generator = ResponseGenerator(personality)
        self.dashboard = Dashboard()
        self.save_load = SaveLoad()
        self.conversation_history = []
        self.logger = Logger()
        self.tts = TTS()
        self.use_tts = False

        self.log_version = "v2.3"


    def process_input(self, user_input):
        """
        Process user input through the complete pipeline.
        Returns the agent's response.
        """
        start = time.time()
        # 1. Update world state with new input
        print("input received")
        self.world_state.update(user_input, self.world_state)
        print("world state updated")
        
        # 2. Update internal state based on new world state
        self.internal_state.update()
        print("internal state updated")
        
        # 3. Generate response intent
        # engagement_mode, response_type, topic, position = self.response_intent.generate()
        # print("response intent generated")
        
        # 4. Generate actual response
        response = self.response_generator.generate(
            self.internal_state, self.world_state, self.conversation_history
        )
        print("response generated")
        
        # 5. Update conversation history
        self.conversation_history.append({"role": "user", "text": user_input})
        if response:
            self.conversation_history.append({"role": "agent", "text": response})
        
        print("conversation history updated")
        
        # Keep history manageable
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        self.dashboard.update(
            internal_state=self.internal_state,
            world_state=self.world_state,
            output_text=response
        )
        print("dashboard updated")
        end = time.time()
        print(f"Processing time: {end - start:.2f} seconds")

        
        log_entry = {
            "version": self.log_version,
            "input": user_input,
            "processing_time": str(end - start) + " seconds",
            "response": response,
            "world_state": self.world_state.situation_summary,
            "emotions": self.internal_state.emotions,
            "goals": self.internal_state.goals,
            "plans": self.internal_state.plans,
            "thoughts": self.internal_state.thoughts,
        }

        self.logger.log(log_entry)

        if self.use_tts:
            print("Playing TTS...")
            self.tts.play_text(response)
        
        return response
    
    def save_state(self, filename=None):
        """
        Save current world state and internal state.
        """
        return self.save_load.save(self.world_state, self.internal_state, filename)
    
    def load_state(self, filename):
        """
        Load world state and internal state from file.
        """
        world_data, internal_data = self.save_load.load(filename)
        
        if world_data and internal_data:
            # Restore world state
            self.world_state.situation_summary = world_data.get("situation_summary", "")
            # self.world_state.relevant_entities = world_data.get("relevant_entities", [])
            self.world_state.recent_events = world_data.get("recent_events", [])
            self.world_state.infered_user_goal = world_data.get("infered_user_goal", "")
            # self.world_state.incomplete_items = world_data.get("incomplete_items", [])
            self.world_state.confidence_level = world_data.get("confidence_level", 0.0)
            
            # Restore internal state
            self.internal_state.emotions = internal_data.get("emotions", {"valence": 0.0, "arousal": 0.0, "confidence": 0.0})
            self.internal_state.goals = internal_data.get("goals", [])
            self.internal_state.plans = internal_data.get("plans", [])
            self.internal_state.memories = internal_data.get("memories", [])
            self.internal_state.thoughts = internal_data.get("thoughts", [])

            self.internal_state.associations.load()
            
            return True
        return False
    
    def get_state_summary(self):
        """
        Get a summary of current agent state.
        """
        return {
            "world_state": {
                "situation": self.world_state.situation_summary,
                "user_goal": self.world_state.infered_user_goal,
                "confidence": self.world_state.confidence_level
            },
            "internal_state": {
                "emotions": self.internal_state.emotions,
                "goals": self.internal_state.goals,
                "plans": self.internal_state.plans,
                "memories": self.internal_state.memories,
                "thoughts": self.internal_state.thoughts
            },
            "conversation_length": len(self.conversation_history)
        }
