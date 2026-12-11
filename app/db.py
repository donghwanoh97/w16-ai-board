import os

from pymongo import MongoClient

# MongoDB 주소는 환경 변수 MONGO_URI로 바꿀 수 있습니다. 없으면 내 컴퓨터(localhost)의 MongoDB를 씁니다.
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.environ.get("MONGO_DB_NAME", "w16_ai_board")

# MongoClient는 실제로 DB를 쓸 때 연결하므로, 여기서 만들어 두어도 서버 시작이 느려지지 않습니다.
# tz_aware=True: 시간을 꺼낼 때 시간대(UTC) 정보를 붙여서 돌려줍니다.
client = MongoClient(MONGO_URI, tz_aware=True)
db = client[DB_NAME]

# 게시글을 저장하는 컬렉션(관계형 DB의 테이블과 비슷)
posts = db["posts"]
