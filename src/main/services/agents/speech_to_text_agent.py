from services.agents.agent import Agent

class SpeechToTextAgent(Agent):
    def __init__(self):
        super().__init__()
        self.agent_type = "speech_to_text"
        self.model = "whisper-1"
