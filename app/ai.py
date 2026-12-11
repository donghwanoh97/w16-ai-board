from dotenv import load_dotenv
from google import genai

load_dotenv()  # .env 파일의 GEMINI_API_KEY를 환경 변수로 읽어 옵니다.

MODEL = "gemini-3.5-flash-lite"  # 무료 등급이 있고 응답이 빠른 모델입니다.
INSTRUCTION = """당신은 게시판 jungle-ai-board의 도우미입니다.
한국어로 짧고 쉽게 답하고, 마크다운 기호는 쓰지 마세요.
게시판 글은 아직 볼 수 없으니, 글 내용을 물으면 볼 수 없다고 말하세요."""


def ask_ai(question):
    client = genai.Client(http_options={"timeout": 30_000})  # 최대 30초 기다립니다. 키는 환경 변수에서 찾습니다.
    result = client.interactions.create(
        model=MODEL,
        system_instruction=INSTRUCTION,
        input=question,
        store=False,  # 대화 기록을 Gemini 서버에 저장하지 않습니다.
    )
    return result.output_text
