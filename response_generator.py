#!python3

import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

'''

Response Generator:
- Takes response intent and generates actual text responses
- Uses OpenAI API for natural language generation
- Incorporates personality, world state, and internal state
- Produces character-consistent responses

Input:
- engagement_mode (NONE, PHATIC, MIRROR, INFORM, DEFLECT, ESCALATE, ASSERT)
- response_type (make_statement, make_observation, make_comment, etc.)
- topic (brief topic of response)
- position (stance/attitude toward the topic)
- internal_state (emotions, goals, plans, memories, thoughts)
- world_state (situation summary, user goal, recent events)
- personality (character traits and speech style)

Output:
- Generated response text
- Or None for NONE engagement mode

'''


class ResponseGenerator:
    def __init__(self, personality):
        self.personality = personality
    
    def generate(self, internal_state, world_state, conversation_history):
        #engagement_mode , response_type, topic, position  <-- Not used in this simplified version
        """
        Generate actual response text based on intent and state information.
        """
        # Handle NONE engagement mode
        #if engagement_mode == "NONE":
        #    return None
        
        '''        
        Response parameters:
        Engagement mode: {engagement_mode}
        Response type: {response_type}
        Topic: {topic}
        Position: {position}
        '''

        recent_history = conversation_history[-5:] if conversation_history else []
        history_text = "\n".join([f"{msg['role']}: {msg['text']}" for msg in recent_history])
        
        prompt = f"""
        You are {self.personality['name']}. Generate a response based on the following parameters:

        Recent conversation:
        {history_text}
        
        Your personality: {self.personality['description']}
        Your traits: {', '.join(self.personality['traits'])}
        Your speech style: {self.personality['speech_style']}
        
        Current context:
        World situation: {world_state.situation_summary}
        User's apparent goal: {world_state.infered_user_goal}
        Recent events: {world_state.recent_events}
        
        Your internal state:
        Emotions: valence={internal_state.emotions['valence']:.2f}, arousal={internal_state.emotions['arousal']:.2f},\
             confidence={internal_state.emotions['confidence']:.2f}, dominance={internal_state.emotions['dominance']:.2f}
        Current goals: {internal_state.goals}
        Current plans: {internal_state.plans}
        Recent thoughts: {internal_state.thoughts}
        
        Generate a natural, in-character response that matches the engagement mode and response type.
        Keep responses concise and conversational unless the engagement mode calls for more depth.
        Do not ask questions to prompt the user to continue the conversation.
        Let conversations end naturally without trying to extend them.
        Response only with the generated text, no additional formatting.
        Try not to state your internal thoughts directly unless relevant to the response.
        Try not to repeat yourself, or reiterate previous statements.
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {"role": "system", "content": f"You are {self.personality['name']}. {self.personality['speech_style']} Generate only the response text, nothing else."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.9  # Higher temperature for creative responses
            )
            
            result = response.choices[0].message.content.strip()
            return result
            
        except Exception as e:
            print(f"Error generating response: {e}")
            
            return ("There seems to be a problem with my AI")
    
    def generate_with_context(self, engagement_mode, response_type, topic, position, internal_state, world_state, conversation_history):
        """
        Generate response with conversation history context.
        """
        # Add recent conversation history to context
        recent_history = conversation_history[-5:] if conversation_history else []
        history_text = "\n".join([f"{msg['role']}: {msg['text']}" for msg in recent_history])
        
        prompt = f"""
        You are {self.personality['name']}. Generate a response based on the conversation context:
        
        Recent conversation:
        {history_text}
        
        Your personality: {self.personality['description']}
        Your traits: {', '.join(self.personality['traits'])}
        Your speech style: {self.personality['speech_style']}
        
        Response parameters:
        Engagement mode: {engagement_mode}
        Response type: {response_type}
        Topic: {topic}
        Position: {position}
        
        Current context:
        World situation: {world_state.situation_summary}
        User's apparent goal: {world_state.infered_user_goal}
        
        Your internal state:
        Emotions: valence={internal_state.emotions['valence']:.2f}, arousal={internal_state.emotions['arousal']:.2f}
        Current thoughts: {internal_state.thoughts[-2:] if internal_state.thoughts else 'None'}
        
        Generate a natural, in-character response that considers the conversation flow.
        Keep responses concise and conversational.
        
        Response only with the generated text, no additional formatting.
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": f"You are {self.personality['name']}. {self.personality['speech_style']} Generate only the response text, nothing else."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.9
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating response with context: {e}")
            return self.generate(engagement_mode, response_type, topic, position, internal_state, world_state)
