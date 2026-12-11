from bson import ObjectId
from flask import Flask, jsonify, request

from db import db

# static_folder="static": app/static 폴더의 파일을 그대로 브라우저에 보냅니다.
# static_url_path="": /index.html 처럼 주소 앞에 /static 없이 접근합니다.
app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    # 홈페이지 주소(/)로 오면 static/index.html을 보냅니다.
    return app.send_static_file("index.html")


def to_json(post):
    # MongoDB의 _id(ObjectId)에는 생성 시각이 들어 있어서 작성일로 사용합니다.
    # _id는 JSON으로 바꿀 수 없는 타입이라 문자열로 바꿉니다.
    return {
        **post,
        "_id": str(post["_id"]),
        "tags": post.get("tags", []),
        "created_at": post["_id"].generation_time.isoformat(),
    }


@app.route("/api/posts")
def list_posts():
    # 최신 글부터 가져옵니다.
    return jsonify([to_json(post) for post in db.posts.find().sort("_id", -1)])


@app.route("/api/posts/<post_id>")
def get_post(post_id):
    # 주소의 id가 ObjectId 형식이 아니거나 해당 글이 없으면 404를 보냅니다.
    post = db.posts.find_one({"_id": ObjectId(post_id)}) if ObjectId.is_valid(post_id) else None
    if post is None:
        return jsonify({"error": "게시글을 찾을 수 없습니다."}), 404
    return jsonify(to_json(post))


@app.route("/api/posts", methods=["POST"])
def create_post():
    # 브라우저가 보낸 JSON에서 필요한 값만 꺼내고, 빈 값이나 문자열이 아닌 값은 거절합니다.
    data = request.get_json()
    post = {}
    for field in ("title", "content", "author"):
        value = data.get(field) if isinstance(data, dict) else None
        if not isinstance(value, str) or not value.strip():
            return jsonify({"error": "제목, 내용, 작성자를 모두 입력해 주세요."}), 400
        post[field] = value.strip()

    # 태그는 선택 입력입니다. 앞뒤 공백과 빈 태그를 없앱니다.
    tags = data.get("tags", [])
    if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        return jsonify({"error": "태그는 문자열 목록이어야 합니다."}), 400
    post["tags"] = [tag.strip() for tag in tags if tag.strip()]

    db.posts.insert_one(post)  # 저장하면 post에 _id가 추가됩니다.
    return jsonify(to_json(post)), 201


if __name__ == "__main__":
    app.run(debug=True)
