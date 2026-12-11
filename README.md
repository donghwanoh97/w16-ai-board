# w16-ai-board

## 프로젝트 목표

작은 게시판 웹 애플리케이션을 만들고, 그 위에 AI 도우미 기능을 붙입니다.

게시판 자체는 복잡하지 않아도 됩니다. 중요한 것은 **게시글 데이터가 AI 검색, 도구 호출, 에이전트 판단에 어떻게 사용되는지** 이해하고 설명할 수 있는 것입니다.

## 기술 스택

### 확정: 게시판

| 구분 | 선택 |
| --- | --- |
| 백엔드 | FastAPI (Python) |
| 화면 | Jinja2(SSR) + HTML/CSS |
| DB | SQLite + SQLAlchemy |
| 구조 | `routes`(화면과 API 입구)와 `services`(순수 로직) 분리 |

### 다음 단계: RAG (그때 결정)

- **벡터 검색**: Chroma 또는 numpy 직접 구현
- **AI API**: OpenAI 또는 Claude
- **AI 질문창**: 이 부분만 JS(fetch)로 API를 호출하고, 필요하면 스트리밍

### 확장

- 도구 호출(Tool calling), MCP 서버, Agent가 모두 `services` 함수를 재사용합니다.

## 폴더 구조

```
app/
  main.py        # FastAPI 앱 진입점
  models.py      # SQLAlchemy 모델
  services/      # 순수 로직 (게시글 CRUD, 검색 등)
  routes/        # 화면(Jinja2)과 API 입구
  templates/     # Jinja2 템플릿
  static/        # CSS, JS
```

## 왜 이렇게 정했나

화면을 만드는 방식으로 SSR과 CSR을 비교했습니다.

**SSR (Jinja2)**
- 장점: 코드량이 가장 적고 구조가 단순합니다. 빌드 도구가 필요 없고, 게시판의 "목록, 보기, 쓰기"와 잘 맞습니다. 게시판을 빨리 끝내고 AI 부분에 시간을 쓸 수 있습니다.
- 단점: 페이지를 이동할 때마다 새로고침됩니다. AI 답변 스트리밍처럼 화면 일부가 실시간으로 바뀌는 기능은 만들기 번거롭습니다.

**CSR (HTML + JS/TS + fetch)**
- 장점: AI 답변 스트리밍 같은 동적 UI를 만들기 쉽습니다. API가 처음부터 생겨서 다른 곳에서 재사용할 수 있습니다.
- 단점: 기능마다 서버 API와 화면 코드를 각각 만들어야 해서 작업량이 늘어납니다. TS를 쓰면 빌드 설정도 필요합니다.

**결론: 섞어서 쓰기**
- 게시판은 Jinja2로 빠르게 만들고, AI 질문창만 JS(fetch)로 API를 호출합니다.
- 로직은 `services`에 모아 두기 때문에, MCP와 Agent는 REST API 없이도 같은 로직을 재사용할 수 있습니다.

그 밖의 선택 이유는 다음과 같습니다.
- **FastAPI**: Python이라 AI SDK와 벡터 검색 라이브러리를 바로 쓸 수 있고, 화면과 JSON API를 한 서버에서 함께 제공할 수 있습니다. 게시판만 놓고 보면 Flask가 조금 더 단순하지만, RAG, MCP, Agent까지 갈 계획이라 처음부터 FastAPI를 골랐습니다.
  - **비동기(async)**: LLM 답변은 몇 초에서 수십 초가 걸립니다. FastAPI는 기다리는 동안 다른 요청을 처리하고, 답변 스트리밍도 기본 기능으로 됩니다. Flask는 기본이 동기라서 기다리는 동안 작업자가 묶입니다.
  - **타입과 Pydantic**: LLM 도구 호출, MCP 도구, Agent 입출력이 모두 "타입이 정해진 JSON"입니다. FastAPI는 Pydantic 모델로 요청과 응답의 타입을 자동으로 검사합니다.
    - 입력 검사: 필수 필드가 없거나 길이 제한을 넘으면 함수가 실행되기 전에 422 에러와 함께 어느 필드가 왜 틀렸는지 돌려줍니다.
    - 출력 정리: `response_model`에 없는 필드(예: 비밀번호)는 응답에서 자동으로 빠집니다.
    - 자동 문서: 서버 실행 후 `/docs`에서 API 목록, 입력과 출력 스키마(필드 이름, 타입, 필수 여부, 길이 제한)를 보고 "Try it out" 버튼으로 바로 호출해 볼 수 있습니다. `/redoc`에는 읽기용 문서가 있습니다.
    - 참고: Jinja2로 HTML을 돌려주는 페이지는 응답 스키마가 표시되지 않습니다. `/docs`가 제대로 쓸모 있는 건 AI 질문 API(`/api/ask`)처럼 JSON을 주고받는 API입니다.
  - **생태계 궁합**: 공식 MCP Python SDK, OpenAI와 Anthropic의 async 클라이언트, LangChain 등이 async와 Pydantic 기반이라 바로 맞물립니다.
- **SQLite**: 별도 DB 서버 없이 파일 하나로 동작해서 설정이 간단합니다.
- **SQLAlchemy**: SQL을 직접 쓰는 대신 Python 클래스와 객체로 DB를 다루는 ORM입니다.
  - 테이블을 Python 클래스로 정의하니까 코드가 읽기 쉽고 오타를 줄일 수 있습니다.
  - DB를 바꾸기 쉽습니다. SQLite에서 PostgreSQL로 옮길 때 접속 주소 한 줄만 바꾸면 됩니다.
  - SQL 인젝션 같은 보안 문제를 기본적으로 막아 줍니다.
  - FastAPI 공식 문서와 예제에서도 SQLAlchemy를 씁니다.
  - 대안: Python 내장 `sqlite3`로 SQL을 직접 써도 게시판은 충분히 만들 수 있습니다.
- **RAG 도구는 나중에 결정**: 게시판을 먼저 완성한 뒤, 실제 데이터 양과 필요에 맞춰 고릅니다.
