# 더미 게시글을 넣는 스크립트입니다. 실행: python app/seed.py
from db import db

POSTS = [
    {"title": "첫 번째 글입니다", "content": "게시판에 오신 것을 환영합니다.", "author": "철수", "tags": ["공지"]},
    {"title": "Flask 시작하기", "content": "Flask로 간단한 서버를 만들어 봤습니다.", "author": "영희", "tags": ["Flask", "Python"]},
    {"title": "MongoDB 사용 후기", "content": "JSON과 비슷해서 다루기 편합니다.", "author": "민수", "tags": ["MongoDB"]},
    {"title": "RAG가 뭔가요?", "content": "검색 결과를 LLM에 함께 넘기는 방식이라고 합니다.", "author": "지은", "tags": ["AI", "RAG"]},
    {"title": "점심 메뉴 추천", "content": "오늘은 김치찌개 어떠세요?", "author": "철수", "tags": ["잡담"]},
]

# 이미 글이 있으면 중복으로 넣지 않습니다.
if db.posts.count_documents({}) == 0:
    db.posts.insert_many(POSTS)
    print(f"더미 게시글 {len(POSTS)}개를 추가했습니다.")
else:
    print("이미 게시글이 있어서 추가하지 않았습니다.")
