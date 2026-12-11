from pymongo import MongoClient

# 로컬 MongoDB의 w16_ai_board 데이터베이스에 연결합니다.
client = MongoClient("mongodb://127.0.0.1:27017")
db = client["w16_ai_board"]
