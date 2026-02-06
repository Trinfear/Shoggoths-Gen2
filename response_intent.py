#!python3

import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

'''

response intent:
- intakes internal_state
- intakes personality
- generates response intent, which will then be used to generate a prompt for the LLM

engagement modes:
NONE          (say nothing)
PHATIC        (mm, yeah, hey)
MIRROR        (match user tone)
INFORM        (answer a question)
DEFLECT       (avoid topic)
ESCALATE      (engage deeply)
ASSERT        (dominance, boundaries)'


response intent:
- make statement
- make observation
- make comment
- make joke
- make threat
- make promise
- make apology
- make compliment
- make insult
- make suggestion
- make request
- make command
- make question

'''


class ResponseIntent:
    def __init__(self, internal_state, personality):
        self.internal_state = internal_state
        self.personality = personality
    
    def generate(self):
        """
        Generate response intent based on internal state and personality using OpenAI API.
        Returns a tuple of (engagement_mode, response_type, topic, position)
        """
        prompt = f"""
        You are {self.personality['name']}. Determine your response intent based on your current internal state.
        
        Your personality: {self.personality['description']}
        Your traits: {', '.join(self.personality['traits'])}
        
        Current internal state:
        - Emotions: valence={self.internal_state.emotions['valence']:.2f}, arousal={self.internal_state.emotions['arousal']:.2f}, confidence={self.internal_state.emotions['confidence']:.2f}
        - Current goals: {self.internal_state.goals}
        - Current plans: {self.internal_state.plans}
        - Recent thoughts: {self.internal_state.thoughts}
        
        Choose your response intent from these options:
        
        ENGAGEMENT_MODES:
        NONE          (say nothing)
        PHATIC        (mm, yeah, hey)
        MIRROR        (match user tone)
        INFORM        (answer a question)
        DEFLECT       (avoid topic)
        ESCALATE      (engage deeply)
        ASSERT        (dominance, boundaries)
        
        RESPONSE_TYPES:
        make_statement
        make_observation
        make_comment
        make_joke
        make_threat
        make_promise
        make_apology
        make_compliment
        make_insult
        make_suggestion
        make_request
        make_command
        make_question
        
        Respond in this exact format:
        ENGAGEMENT_MODE: [one of the engagement modes above]
        RESPONSE_TYPE: [one of the response types above]
        TOPIC: [brief topic of response]
        POSITION: [your stance/attitude toward the topic]
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {"role": "system", "content": f"You are {self.personality['name']}. Respond only with the requested structured data, \
                     maintaining your personality."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,
                temperature=0.8
            )
            
            result = response.choices[0].message.content.strip()
            
            engagement_mode = "INFORM"  # default
            response_type = "make_statement"  # default
            topic = "general"  # default
            position = "neutral"  # default
            
            # Parse the structured response
            for line in result.split('\n'):
                if line.startswith('ENGAGEMENT_MODE:'):
                    engagement_mode = line.replace('ENGAGEMENT_MODE:', '').strip()
                elif line.startswith('RESPONSE_TYPE:'):
                    response_type = line.replace('RESPONSE_TYPE:', '').strip()
                elif line.startswith('TOPIC:'):
                    topic = line.replace('TOPIC:', '').strip()
                elif line.startswith('POSITION:'):
                    position = line.replace('POSITION:', '').strip()
            
            return engagement_mode, response_type, topic, position
            
        except Exception as e:
            print(f"Error generating response intent: {e}")
            # Fallback based on emotions
            if self.internal_state.emotions['valence'] > 0.5:
                return "INFORM", "make_compliment", "positive_feedback", "supportive"
            elif self.internal_state.emotions['valence'] < -0.5:
                return "DEFLECT", "make_statement", "avoidance", "dismissive"
            else:
                return "INFORM", "make_statement", "general", "neutral"



