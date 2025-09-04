from openai import OpenAI
from models.agent import Agent as AgentModel
from config import OPENAI_API_KEY
# from common import error as ErrorCode
import json, re, logging, time
class Agent:
    def __init__(self):
        self.agent_type = 'Default'
        self.client = OpenAI(
            api_key=OPENAI_API_KEY
        )
        self.model = "gpt-4o"
        """
        system_message:	AI의 역할과 행동 방식을 정의
        AI가 특정 대화 상황에서 어떤 태도, 성격, 스타일 또는 역할을 따라야 하는지 설정.
        """
        self.system_message = None
        """
        user_message: 사용자의 요청 및 질문 전달
        AI가 어떤 작업을 수행해야 하는지 구체적으로 지시.
        """
        self.user_message = None
        """
        assistant_message: 사용자 요청에 대한 AI의 응답
        system 프롬프트의 지침과 user 프롬프트의 요청에 따라 생성된 AI의 응답.
        """
        self.assistant_message = None
        
        self.vaild_json_retries = 0
        
    def process(self, 
                input = None, 
                input_file = None,
                vaild_json=True, 
                vaild_json_retry_max=3,
                vaild_code_block=True) -> AgentModel :
        start_time = time.time()
        # If Voice Agent
        if self.model == 'whisper-1':
            if input_file == None:
                print(f"[{self.agent_type} Agent Task] Input File is None")
                return None
            with open(input_file, "rb") as audio_file:
                transcription = self.client.audio.transcriptions.create(
                        model=self.model, 
                        file=audio_file
                        )
            print(f"[{self.agent_type} Agent Task] Transcription: {transcription.text}")
            return transcription.text
        request = {
            "model": self.model,
            "store": False,
            "messages": [
                {"role": "developer", "content": str(self.system_message) if self.system_message else ""},
                {"role": "user", "content": str(self.user_message) if self.user_message else str(input)},
                {"role": "assistant", "content": str(self.assistant_message) if self.assistant_message else ""}
            ]
        }
        response = self.client.chat.completions.create(**request)
        response = response.choices[0].message.content
        
        if vaild_code_block:
            response = re.sub(r"```json|```", "", response).strip()
                
        if vaild_json:
            try:
                response = json.loads(response)
            except json.JSONDecodeError:
                self.vaild_json_retries += 1
                print(f"Response is not Form JSON Retry ... ({self.vaild_json_retries + 1}/{vaild_json_retry_max})")
                if self.vaild_json_retries < vaild_json_retry_max:
                    # 재귀 호출 대신 새로운 요청을 보냄
                    request["messages"][1]["content"] = f"이전 응답이 JSON 형식이 아니었습니다. 다시 JSON 형식으로 응답해주세요: {str(input)}"
                    response = self.client.responses.completions.create(**request)
                    response = response.choices[0].message.content
                    if vaild_code_block:
                        response = re.sub(r"```json|```", "", response).strip()
                    try:
                        response = json.loads(response)
                    except json.JSONDecodeError:
                        print(f"Failed to parse JSON after {self.vaild_json_retries + 1} attempts")
                        response = {"error": "Failed to parse JSON response"}
                else:
                    print(f"Failed to parse JSON after {vaild_json_retry_max} attempts")
                    response = {"error": "Failed to parse JSON response"}
                    
        print(f"[{self.agent_type} Agent Task] Response: /n {response}")
        end_time = time.time()
        print(f"[{self.agent_type} Agent Task] Duration: {end_time - start_time}")
        return AgentModel(agent_id=self.agent_type,
                          model=self.model, 
                          input=input, 
                          output=response, 
                          duration=int(end_time - start_time))