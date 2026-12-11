import sys
from pathlib import Path

import mongomock
import pytest

# python app/app.py 로 실행할 때처럼 app 폴더를 import 경로에 넣습니다.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

import db  # noqa: E402
from app import app as flask_app  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    # 진짜 MongoDB 대신 메모리에서 동작하는 가짜 MongoDB(mongomock)를 씁니다.
    fake_posts = mongomock.MongoClient(tz_aware=True).db.posts
    monkeypatch.setattr(db, "posts", fake_posts)
    return flask_app.test_client()
