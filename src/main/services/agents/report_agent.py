from services.agents.agent import Agent
from typing import Dict, Any, List

class ReportAgent(Agent):
    def __init__(self):
        super().__init__(
            system_message="""당신은 대화 내용을 분석하여 상세한 보고서를 작성하는 전문가입니다.
다음 형식으로 보고서를 작성해주세요:
{
    "title": "대화 요약 제목",
    "summary": "전체 대화 내용 요약",
    "key_points": [
        "주요 포인트 1",
        "주요 포인트 2",
        ...
    ],
    "emotion_analysis": {
        "overall": "전반적인 감정 상태",
        "trend": "감정 변화 추이",
        "recommendations": "감정 상태 개선을 위한 제안"
    },
    "health_status": {
        "physical": "신체적 건강 상태",
        "mental": "정신적 건강 상태",
        "concerns": "우려되는 건강 이슈"
    },
    "recommendations": [
        "건강 관리 제안 1",
        "건강 관리 제안 2",
        ...
    ]
}""",
            user_message="다음 대화 내용을 분석하여 보고서를 작성해주세요:",
            assistant_message="네, 대화 내용을 분석하여 보고서를 작성하겠습니다."
        )

    def process(self, input: List[Dict[str, Any]]) -> Dict[str, Any]:
        # 대화 이력을 문자열로 변환
        chat_history = "\n".join([
            f"[{chat['role']}] {chat['content']} (감정: {chat['emotion']})"
            for chat in input
        ])
        
        # Agent의 process 메서드 호출
        response = super().process(input=chat_history)
        
        # 응답이 JSON 형식인지 확인하고 파싱
        try:
            if isinstance(response.output, str):
                import json
                response.output = json.loads(response.output)
        except Exception as e:
            print(f"Error parsing report output: {e}")
            response.output = {
                "error": "Failed to parse report output",
                "raw_output": response.output
            }
        
        return response 