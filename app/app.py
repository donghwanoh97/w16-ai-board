from flask import Flask, jsonify

from db import db

# static_folder="static": app/static 폴더의 파일을 그대로 브라우저에 보냅니다.
# static_url_path="": /index.html 처럼 주소 앞에 /static 없이 접근합니다.
app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    # 홈페이지 주소(/)로 오면 static/index.html을 보냅니다.
    return app.send_static_file("index.html")


@app.route("/api/posts")
def list_posts():
    # 최신 글부터 가져옵니다. _id는 JSON으로 바꿀 수 없는 타입이라 문자열로 바꿉니다.
    posts = list(db.posts.find().sort("_id", -1))
    for post in posts:
        post["_id"] = str(post["_id"])
    return jsonify(posts)


if __name__ == "__main__":
    app.run(debug=True)
