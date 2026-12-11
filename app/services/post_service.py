"""게시글 로직. Flask를 모르는 순수 함수라서 나중에 MCP, Agent에서도 그대로 씁니다."""
from datetime import datetime, timezone

from bson import ObjectId

import db

TITLE_MAX_LENGTH = 100


def to_dict(post):
    """MongoDB 문서를 JSON으로 보낼 수 있는 dict로 바꿉니다."""
    return {
        "id": str(post["_id"]),  # ObjectId는 JSON이 아니므로 문자열로 바꿉니다.
        "title": post["title"],
        "content": post["content"],
        "author": post["author"],
        # 예: "2026-12-11T02:30:00+00:00" (UTC 기준, 초 단위까지)
        "created_at": post["created_at"].isoformat(timespec="seconds"),
        "updated_at": post["updated_at"].isoformat(timespec="seconds"),
    }


def create_post(title, content, author):
    """게시글을 검사하고 저장한 뒤, 저장된 게시글을 돌려줍니다. 입력이 잘못되면 ValueError를 냅니다."""
    title = (title or "").strip()
    content = (content or "").strip()
    author = (author or "").strip() or "익명"

    if not title:
        raise ValueError("제목을 입력해 주세요.")
    if len(title) > TITLE_MAX_LENGTH:
        raise ValueError(f"제목은 {TITLE_MAX_LENGTH}자 이하로 입력해 주세요.")
    if not content:
        raise ValueError("내용을 입력해 주세요.")

    now = datetime.now(timezone.utc)
    post = {
        "title": title,
        "content": content,
        "author": author,
        "created_at": now,
        "updated_at": now,
    }
    result = db.posts.insert_one(post)  # MongoDB가 _id를 만들어 줍니다.
    post["_id"] = result.inserted_id
    return to_dict(post)


def get_post(post_id):
    """id로 게시글 하나를 찾습니다. id 형식이 틀렸거나 글이 없으면 None을 돌려줍니다."""
    if not ObjectId.is_valid(post_id):
        return None
    post = db.posts.find_one({"_id": ObjectId(post_id)})
    if post is None:
        return None
    return to_dict(post)
