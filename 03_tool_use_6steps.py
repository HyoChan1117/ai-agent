"""
Tool Use 6단계

1. 함수/API 구현
2. Tool metadata 정의 (schema)
3. LLM API 요청 시 tools(schema) 포함
4. Tool routing / dispatch 구현
5. Tool result handling (LLM response injection)
6. 테스트 및 검증
"""

import json
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

client = Anthropic()
MODEL = "claude-sonnet-4-5"

# 1. 함수/API 구현
# 실제 실행될 함수 구현
def get_weather(city: str) -> dict:
    # 실제 서비스에서는 외부 날씨 API를 호출하지만, 여기서는 더미 데이터 반환
    dummy_weather = {
        "서울": {"temperature": 12, "condition": "맑음", "humidity": 45},
        "부산": {"temperature": 16, "condition": "흐림", "humidity": 60},
        "제주": {"temperature": 18, "condition": "비", "humidity": 80},
        "대구": {"temperature": 30, "condition": "맑음", "humidity": 70},
        "Tokyo": {"temperature": 14, "condition": "Cloudy", "humidity": 55},
        "New York": {"temperature": 8, "condition": "Sunny", "humidity": 40},
    }
    if city in dummy_weather:
        return dummy_weather[city]
    return {"error": f"'{city}'의 날씨 정보를 찾을 수 없습니다."}


# 2. Tool metadata 정의 (schema)
# LLM이 읽을 수 있는 JSON Schema 형태로 도구 명세 작성
# description이 명확해야 LLM이 도구를 잘 선택할 수 있음
tools = [
    {
        "name": "get_weather",
        "description": "특정 도시의 현재 날씨 정보를 반환합니다. 기온(°C), 날씨 상태, 습도(%)를 포함합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "날씨를 조회할 도시 이름 (예: 서울, 부산, Tokyo)",
                }
            },
            "required": ["city"],
        },
    }
]


# 3. LLM API 호출
# tools(schema)를 포함하여 LLM API 호출
def ask_with_tools(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        tools=tools,
        messages=messages,
    )

    # 4. Tool routing / dispatch 구현
    # LLM이 반환한 도구 이름을 보고 실제 함수 매핑/실행
    while response.stop_reason == "tool_use":
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input

                # 도구 이름에 따라 실제 함수 실행
                if tool_name == "get_weather":
                    result = get_weather(**tool_input)
                else:
                    result = {"error": f"알 수 없는 도구: {tool_name}"}

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, ensure_ascii=False),
                })

        # 5. Tool result handling (LLM response injection)
        # 도구 실행 결과를 tool_result로 LLM에 다시 전달
        messages = [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": response.content},
            {"role": "user", "content": tool_results},
        ]

        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            tools=tools,
            messages=messages,
        )

    # 최종 텍스트 응답 추출
    for block in response.content:
        if hasattr(block, "text"):
            return block.text

    return "(응답 없음)"


# 6. 테스트 및 검증
# 사용자가 직접 질문을 입력하면 날씨 답변을 반환
if __name__ == "__main__":
    print("날씨 챗봇입니다. 종료하려면 'q' 또는 'quit'을 입력하세요.")
    print("-" * 50)

    while True:
        user_input = input("Q: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("q", "quit"):
            break
        print(f"A: {ask_with_tools(user_input)}")
        print("-" * 50)
