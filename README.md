# w16-ai-board

## 프로젝트 목표

작은 게시판 웹 애플리케이션을 만들고, 그 위에 AI 도우미 기능을 붙입니다.

게시판 자체는 복잡하지 않아도 됩니다. 중요한 것은 **게시글 데이터가 AI 검색, 도구 호출, 에이전트 판단에 어떻게 사용되는지** 이해하고 설명할 수 있는 것입니다.

## 기술 스택

| 구분 | 선택 |
| --- | --- |
| Frontend | HTML + CSS + JavaScript |
| API 호출 | fetch |
| Backend | Flask (Python) |
| Database | MongoDB (PyMongo) |
| AI API | OpenAI API |
| Vector Store | Chroma |
| 구조 | `routes`(JSON API 입구)와 `services`(순수 로직) 분리 |

### 동작 방식 (CSR)

- 서버는 HTML을 만들지 않고 JSON API만 제공합니다.
- 브라우저의 JavaScript가 `fetch`로 API를 호출하고, 받은 JSON으로 게시판 목록, 보기, 쓰기 화면과 AI 질문창을 그립니다.

### 확장

- 도구 호출(Tool calling), MCP 서버, Agent가 모두 `services` 함수를 재사용합니다.
- 로직이 `services`에 모여 있어서, MCP와 Agent는 REST API를 거치지 않고도 같은 로직을 쓸 수 있습니다.

## 폴더 구조

```
app/
  app.py         # Flask 앱 진입점
  db.py          # MongoDB 연결
  services/      # 순수 로직 (게시글 CRUD, 검색, AI 질문 등)
  routes/        # JSON API 입구
  static/        # HTML, CSS, JS (화면)
```

## 왜 이렇게 정했나

- **HTML + CSS + JavaScript (CSR)**: 빌드 도구 없이 바로 시작할 수 있습니다. API가 처음부터 생겨서 화면, 도구 호출, MCP가 같은 API와 로직을 함께 쓸 수 있고, AI 답변처럼 화면 일부만 바뀌는 기능을 만들기 쉽습니다.
- **fetch**: 브라우저 내장 기능이라 별도 라이브러리가 필요 없습니다.
- **Flask**: 구조가 단순하고 코드량이 적어서 작은 게시판을 빠르게 만들고 AI 부분에 시간을 쓸 수 있습니다. Python이라 OpenAI SDK와 Chroma를 바로 쓸 수 있습니다.
- **MongoDB**: 게시글을 JSON과 비슷한 문서로 그대로 저장하므로, API 응답이나 LLM에 넘길 데이터로 바꾸기 쉽습니다. 스키마를 미리 고정하지 않아도 돼서 필드를 추가하기 편합니다.
- **OpenAI API**: 텍스트 생성과 임베딩을 한 API로 해결할 수 있고, 도구 호출을 지원합니다.
- **Chroma**: Python에서 설치만 하면 로컬에서 바로 쓸 수 있는 벡터 DB라, 게시글 임베딩을 저장하고 비슷한 글을 찾는 RAG 검색을 간단히 구현할 수 있습니다.

## 실행 방법

### 1. MongoDB 실행

Docker가 있으면 아래 한 줄로 MongoDB를 띄울 수 있습니다.

```bash
docker run -d --name w16-mongo -p 27017:27017 mongo:7
```

기본 주소는 `mongodb://localhost:27017`, DB 이름은 `w16_ai_board`입니다. 다른 곳의 MongoDB(예: Atlas)를 쓰려면 환경 변수로 바꿉니다.

```bash
export MONGO_URI="mongodb+srv://..."
export MONGO_DB_NAME="w16_ai_board"
```

### 2. 서버 실행

```bash
pip install -r requirements.txt
python app/app.py
```

브라우저에서 http://127.0.0.1:5000 을 열면 홈페이지가 보입니다. http://127.0.0.1:5000/write.html 에서 글을 쓸 수 있습니다.

### 3. 테스트

테스트는 진짜 MongoDB 대신 메모리에서 동작하는 mongomock을 씁니다.

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
```

## API

| 메서드 | 주소 | 설명 |
| --- | --- | --- |
| POST | `/api/posts` | 게시글 작성 |
| GET | `/api/posts/<id>` | 게시글 상세 조회 |

### 게시글 필드

| 필드 | 설명 |
| --- | --- |
| `id` | MongoDB `_id`를 문자열로 바꾼 값. 나중에 Chroma 임베딩의 `post_id`로 연결합니다. |
| `title` | 제목 (필수, 최대 100자) |
| `content` | 본문 (필수). RAG에서 임베딩하는 대상입니다. |
| `author` | 작성자 이름 (비우면 `익명`) |
| `created_at` | 작성 시각 (서버가 넣음, UTC) |
| `updated_at` | 수정 시각 (서버가 넣음, UTC) |

### 예시

```bash
curl -X POST http://127.0.0.1:5000/api/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "환불 규정 안내", "content": "구매 후 7일 이내 환불 가능합니다.", "author": "donghwan"}'
```

```json
{
  "id": "665f1c2a9b1e8a3d4c5f6789",
  "title": "환불 규정 안내",
  "content": "구매 후 7일 이내 환불 가능합니다.",
  "author": "donghwan",
  "created_at": "2026-12-11T02:30:00+00:00",
  "updated_at": "2026-12-11T02:30:00+00:00"
}
```

```bash
curl http://127.0.0.1:5000/api/posts/665f1c2a9b1e8a3d4c5f6789
```

에러가 나면 `{"error": "메시지"}` 형태로 응답합니다.

- `400`: 제목이나 내용이 비었거나, 제목이 100자를 넘거나, JSON이 아닐 때
- `404`: 그런 id의 게시글이 없거나 id 형식이 틀렸을 때
