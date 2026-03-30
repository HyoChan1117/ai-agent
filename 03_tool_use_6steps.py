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
MODEL = "claude-sonnet-4"

# 1. 함수/API 구현
# 실제 실행될 함수 구현


# 2. Tool metadata 정의 (schema)
# LLM이 읽을 수 있는 JSON Schema 형태로 도구 명세 작성
# description을 명확하게 해야 