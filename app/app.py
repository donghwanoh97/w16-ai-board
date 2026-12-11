from flask import Flask

from routes.posts import posts_bp

# static_folder="static": app/static 폴더의 파일을 그대로 브라우저에 보냅니다.
# static_url_path="": /index.html 처럼 주소 앞에 /static 없이 접근합니다.
app = Flask(__name__, static_folder="static", static_url_path="")

# JSON 응답에서 한글이 \uXXXX로 바뀌지 않게 합니다.
app.json.ensure_ascii = False

# /api/posts 로 시작하는 API를 등록합니다.
app.register_blueprint(posts_bp)


@app.route("/")
def home():
    # 홈페이지 주소(/)로 오면 static/index.html을 보냅니다.
    return app.send_static_file("index.html")


if __name__ == "__main__":
    app.run(debug=True)
