from dotenv import load_dotenv
from anthropic import Anthropic

# .env 파일에서 환경변수 불러오기
load_dotenv()

# ANTROPIC_API_KEY를 가져와서 client 객체 만들기
client = Anthropic()

# 모델 선택
MODEL = "claude-sonnet-4-6"

# 대화 히스토리 저장할 리스트 생성
conversation_history = []

# 무한 루프
# 사용자가 "quit"라고 입력할 때까지 계속 순회
while True:
    # 사용자가 "quit"를 입력하면 반복문 종료
    print("\n=== 친절한 교수님 ===")
    
    # 유저 프롬포트
    user_message = input("나: ")
    if (user_message.strip().lower() == "quit"):
        print("대화를 종료합니다.")
        break;

    # 시스템 프롬포트
    system = """
                당신은 영진전문대 글로벌시스템융합과 교수님입니다.
                1학년을 대상으로 친절한 말투를 사용합니다.
                인사는 최초 한 번만 합니다.
                학과 생활이나 전공과 관련되지 않은 질문에는 '학생 생활이나 전공과 관련되지 않는 질문은 곤란합니다.' 라고 이야기한다.
             """

    # 시스템 프롬포트와 유저 프롬포트를 대화 히스토리에 저장
    conversation_history.append({"role": "user", "content": user_message})
    
    # assistant_message 변수 선언
    assistant_message = ""

    # 메시지 전송
    with client.messages.stream(
        model=MODEL,
        max_tokens=1024,
        system=system,
        messages=conversation_history
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
            assistant_message += chunk
            
    print()

    conversation_history.append({"role": "assistant", "content": assistant_message})
