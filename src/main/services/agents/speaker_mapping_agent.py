from services.agents.agent import Agent
from models.chat_message import ChatMessage
from datetime import datetime

class SpeakerMappingAgent(Agent):
    def __init__(self):
        super().__init__()
        self.agent_type = "speaker_mapping"
        self.system_message = """
        당신은 텍스트 분석을 전문으로 하는 도우미입니다.
        당신은 대화의 텍스트를 "question"과 "answer"로 나누고 대화 형식으로 변환해야 합니다.
        대화의 텍스트와 변환한 대화는 한국어로 작성되어 있습니다.
        """
        self.assistant_message = """
        화자를 구분한 결과를 항상 JSON format의 결과로 출력하시오. 형식 예:
        [
            {{"idx" : 0, "type": "question", "content": "안녕하세요, 선생님! 오늘 밤에는 푹 주무셨어요?"}},
            {{"idx" : 1, "type": "answer", "content": "어, 그래. 밤새 비가 와서 바람 소리가 좀 시끄럽긴 했지만 나쁘진 않았어."}},
            {{"idx" : 2, "type": "question", "content": "그렇군요. 그래도 숙면하셨다니 다행이에요. 무릎은 괜찮으세요? 어제 조금 불편하셨잖아요."}},
            {{"idx" : 3, "type": "answer", "content": "무릎은 여전히 조금 욱신거리는데, 뭐 나이 들어서 그런 거지."}}
        ]
        """
   
    def mapping_entity(self, chat_hist_content, session_id):
        result = []
        for idx, chat in enumerate(chat_hist_content):
            end = False
            if idx == len(chat_hist_content) - 1:
                end = True
            result.append(ChatMessage(
                session_id=session_id,
                idx=idx,
                role=chat.get('type'),
                end=end,
                content=chat.get('content'),
                created_at=datetime.now(),
                updated_at=datetime.now()
            ))
        # 화자 매핑을 통한 대화 내용 분석
        return result