"""게시글 JSON API. 요청을 받아 services 함수를 부르고, 결과를 JSON으로 돌려주는 입구입니다."""
from flask import Blueprint, jsonify, request

from services import post_service

posts_bp = Blueprint("posts", __name__, url_prefix="/api/posts")


@posts_bp.post("")
def create_post():
    # silent=True: 본문이 JSON이 아니면 에러 대신 None을 줍니다.
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON 형식으로 보내 주세요."}), 400

    try:
        post = post_service.create_post(
            title=data.get("title"),
            content=data.get("content"),
            author=data.get("author"),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    return jsonify(post), 201  # 201 Created: 새로 만들어졌다는 뜻


@posts_bp.get("/<post_id>")
def get_post(post_id):
    post = post_service.get_post(post_id)
    if post is None:
        return jsonify({"error": "게시글을 찾을 수 없습니다."}), 404
    return jsonify(post)
