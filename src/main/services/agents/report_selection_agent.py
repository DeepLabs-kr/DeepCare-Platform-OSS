from services.agents.agent import Agent
from config import OPENAI_MODEL_REPORT

class SelectionAgent(Agent):
    def __init__(self):
        super().__init__()
        self.agent_type = "selection"
        self.model = OPENAI_MODEL_REPORT
        self.system_message = """
        다음은 대화의 텍스트입니다. 
        [판단 항목] 중 '주거환경', '경제상태', '사회적관계', '여가활동'를 반드시 포함하며
        제공하는 대화 내용 내에서 '추가적으로 판단할 수 있는' 1개 이상 항목에 대해서 정도를 평가하세요:
        
        [판단 항목]
        {
            "type": "HousingCondition", 
            "display_name": "주거환경",
            "content": "주거환경에 대한 평가"
        },
        {
            "type": "EconomicStatus", 
            "display_name": "경제상태",
            "content": "경제상태에 대한 평가
        },
        {
            "type": "SocialRelationships", 
            "display_name": "사회적관계"
            "content": "사회적관계에 대한 평가
        },
        {
            "type": "LeisureActivities", 
            "display_name": "여가활동",
            "content": "여가활동에 대한 평가
        },
        {
            "type": "ADL", 
            "display_name": "ADL",
            "content" : "개인이 일상생활을 수행할 때 보행 관련 능력을 측정하는 지표",
            "condition": {
                "good" : "독립보행",
                "average" : "보행보조기 사용",
                "poor" : "보조 필요"
            }
        },
        {
            "type": "IADL", 
            "display_name": "IADL",
            "content" : "개인이 일상생활을 수행할 때 투약능력을 측정하는 지표",
            "condition": {
                "good" : "정해진시간에 투약 또는 해당없음",
                "average" : "가끔 약 복용을 잊은 적이 있음",
                "poor" : "복용을 중단하는 경우가 빈번함"
            }
        },
        {
            "type": "Bathing", 
            "display_name": "목욕",
            "content" : "개인이 일상생활을 수행할 때 목욕능력을 측정하는 지표",
            "condition": {
                "good" : "독립 목욕",
                "average" : "목욕 보조가 필요",
                "poor" : "목욕 보조가 필요"
            }
        },
        {
            "type": "Feeding", 
            "display_name": "식사",
            "content" : "하루 식사 횟수를 기준으로 측정하는 지표",
            "condition": {
                "good" : "3회 이상 식사",
                "average" : "2회 식사",
                "poor" : "1회 이하 식사"
            }
        },
        {
            "type": "Toileting", 
            "display_name": "배변",
            "content" : "일주일 기준 배변 실수 횟수 기준으로 측정하는 지표",
            "condition": {
                "good" : "1회 미만",
                "average" : "1, 2회",
                "poor" : "3회 이상"
            }
        },
        {
            "type": "Depression", 
            "display_name": "우울",
            "content" : "우울증상을 측정하는 지표",
            "condition": {
                "good" : "독립 이동",
                "average" : "보조가 필요한 이동",
                "poor" : "이동 보조가 필요"
            }
        },
        {
            "type": "CognitiveFunction", 
            "display_name": "인지",
            "content" : "인지기능을 측정하는 지표",
            "condition": {
                "good" : "정상",
                "average" : "건망증 정도 수준",
                "poor" : "경도인지장애 이상 수준"
            }
        },
        {
            "type": "Delusion",
            "display_name": "망상",
            "content" : "망상증상을 측정하는 지표",
            "condition": {
                "good" : "없음",
                "average" : "가끔",
                "poor" : "자주"
            }
        },
        {
            "type": "Aggression",
            "display_name": "공격성",
            "content" : "공격성을 측정하는 지표",
            "condition": {
                "good" : "없음",
                "average" : "가끔",
                "poor" : "자주"
            }
        },
        {
            "type": "Hallucination",
            "display_name": "환각",
            "content" : "환각증상을 측정하는 지표",
            "condition": {
                "good" : "없음",
                "average" : "가끔",
                "poor" : "자주"
            }
        },
        {
            "type": "Wandering",
            "display_name": "배회",
            "content" : "배회를 측정하는 지표",
            "condition": {
                "good" : "없음",
                "average" : "가끔",
                "poor" : "자주"
            }
        },
        {
            "type": "Sleep",
            "display_name": "피로",
            "content" : "1개월 기준으로 피로도를 측정하는 지표",
            "condition": {
                "good" : "없음",
                "average" : "가끔",
                "poor" : "자주"
            }
        },
        {
            "type": "Vision",
            "display_name": "시력",
            "content" : "시력을 측정하는 지표",
            "condition": {
                "good" : "정상(안경사용포함)",
                "average" : "1미터 정도 떨어진 글씨는 읽을 수 있음",
                "poor" : "눈 앞에 근접한 글씨만 읽을 수 있거나 그 이하"
            }
        },
        {
            "type": "Hearing",
            "display_name": "청력",
            "content" : "청력을 측정하는 지표",
            "condition": {
                "good" : "정상(보청기 사용포함)",
                "average" : "가까운 곳에서 대화 가능",
                "poor" : "큰 소리만 들을 수 있음"
            }
        }
        
        [평가 조건]
        평가 시 다음과 같은 조건을 따라야 합니다:
        - [판단 항목]에 대한 평가는 대화 내용에서 판단할 수 있는 항목에 대해서만 진행합니다.
        - "good", "average", "poor" 중 오로지 하나의 값만 선택하여 true로 표기한다.
        - 평가 시에 [판단 항목]에서 제시한 "condition"을 참고하여 평가합니다. "condition"이 없는 항목은 대화 내용에서 판단하여 평가합니다.
        - 만약 판단을 하기 어렵다면 "average"로 판단하세요.
        """
        self.assistant_message = """
        판단한 결과를 JSON 형식으로 반환하세요. 형식 예:
        [
            {{"type" : "HousingCondition", "display_name": "주거환경", "good": true, "average": false, "poor": false}},
            {{"type" : "EconomicStatus", "display_name": "경제상태", "good": false, "average": true, "poor": false}},
            {{"type" : "SocialRelationships", "display_name": "사회적관계", "good": false, "average": false, "poor": true}},
            {{"type" : "LeisureActivities", "display_name": "여가활동", "good": true, "average": false, "poor": false}}
        ]
        """
