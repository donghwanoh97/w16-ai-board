from pymongo import MongoClient

# 로컬 MongoDB의 w16_ai_board 데이터베이스에 연결합니다.
client = MongoClient("mongodb://127.0.0.1:27017")
db = client["w16_ai_board"]

# 글마다 댓글을 빨리 찾기 위한 인덱스입니다. 이미 있으면 아무 일도 하지 않습니다.
db.comments.create_index("post_id")
