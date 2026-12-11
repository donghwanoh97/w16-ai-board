def test_create_and_get_post(client):
    res = client.post("/api/posts", json={"title": "환불 규정", "content": "7일 이내 환불", "author": "donghwan"})
    assert res.status_code == 201
    created = res.get_json()
    assert created["title"] == "환불 규정"
    assert created["created_at"] == created["updated_at"]

    res = client.get(f"/api/posts/{created['id']}")
    assert res.status_code == 200
    assert res.get_json() == created


def test_author_defaults_to_anonymous(client):
    res = client.post("/api/posts", json={"title": "제목", "content": "내용"})
    assert res.get_json()["author"] == "익명"


def test_create_requires_title_and_content(client):
    assert client.post("/api/posts", json={"content": "내용"}).status_code == 400
    assert client.post("/api/posts", json={"title": "제목", "content": "  "}).status_code == 400
    assert client.post("/api/posts", data="not json").status_code == 400


def test_title_max_length(client):
    assert client.post("/api/posts", json={"title": "가" * 100, "content": "x"}).status_code == 201
    assert client.post("/api/posts", json={"title": "가" * 101, "content": "x"}).status_code == 400


def test_get_missing_or_invalid_id(client):
    assert client.get("/api/posts/000000000000000000000000").status_code == 404
    assert client.get("/api/posts/not-an-id").status_code == 404
