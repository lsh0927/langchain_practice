# LangChain 개발을 위한 MCP 서버 가이드

## 🔌 MCP(Model Context Protocol)란?

MCP는 Claude Code가 외부 도구, 데이터베이스, API와 통합할 수 있게 해주는 표준 프로토콜입니다. LangChain 개발 시 다음과 같은 작업을 더 효율적으로 수행할 수 있습니다:

- 파일 시스템 탐색 및 관리
- 웹 리소스 가져오기
- 데이터베이스 쿼리
- 외부 API 호출
- Git 저장소 관리

## 🎯 LangChain 개발에 필수적인 MCP 서버

### 1. Filesystem MCP ⭐⭐⭐⭐⭐
**왜 필요한가?**
- PDF, CSV, TXT 등 다양한 문서 파일 관리
- 벡터 DB 저장 디렉토리 탐색
- 학습 데이터셋 구조 파악

**주요 기능:**
- 파일/디렉토리 탐색
- 파일 읽기/쓰기
- 파일 메타데이터 조회

**설치 방법:**
```bash
npm install -g @modelcontextprotocol/server-filesystem
```

**사용 예시:**
- LangChain 문서 로더가 읽을 PDF 파일 확인
- 청크 데이터 저장 경로 관리
- 임베딩 캐시 파일 관리

---

### 2. Brave Search MCP ⭐⭐⭐⭐⭐
**왜 필요한가?**
- LangChain 최신 문서 및 예제 검색
- RAG 시스템 구축 시 참고 자료 수집
- 임베딩 모델 성능 비교 정보 검색

**주요 기능:**
- 실시간 웹 검색
- 최신 기술 문서 접근
- StackOverflow, GitHub 이슈 검색

**설치 방법:**
```bash
npm install -g @modelcontextprotocol/server-brave-search
```

**설정:**
1. [Brave Search API](https://brave.com/search/api/) 가입
2. API 키 발급 (무료 플랜: 월 2,000 쿼리)
3. MCP 설정에 API 키 추가

**사용 예시:**
- "LangChain ChromaDB 최신 사용법"
- "OpenAI Embeddings vs Sentence Transformers 비교"
- "RAG 시스템 최적화 팁 2024"

---

### 3. Sequential Thinking MCP ⭐⭐⭐⭐
**왜 필요한가?**
- 복잡한 RAG 파이프라인 설계
- 청킹 전략 최적화
- 프롬프트 엔지니어링

**주요 기능:**
- 단계별 사고 과정 추적
- 복잡한 문제 분해
- 의사 결정 트리 생성

**설치 방법:**
```bash
npx -y @modelcontextprotocol/create-server sequential-thinking
```

**사용 예시:**
- "대용량 PDF 처리를 위한 최적 청킹 전략 설계"
- "다국어 RAG 시스템 아키텍처 설계"

---

### 4. Fetch MCP ⭐⭐⭐⭐
**왜 필요한가?**
- LangChain 공식 문서 가져오기
- GitHub 예제 코드 다운로드
- 외부 API 테스트

**주요 기능:**
- HTTP GET/POST 요청
- JSON/HTML 파싱
- 웹 스크래핑

**설치 방법:**
```bash
npm install -g @modelcontextprotocol/server-fetch
```

**사용 예시:**
```python
# LangChain 최신 릴리스 정보 가져오기
# https://api.github.com/repos/langchain-ai/langchain/releases/latest

# HuggingFace 모델 메타데이터 조회
# https://huggingface.co/api/models/jhgan/ko-sroberta-multitask
```

---

### 5. Memory MCP ⭐⭐⭐
**왜 필요한가?**
- Claude와의 대화 내용 저장
- 프로젝트 진행 상황 기록
- 실험 결과 메모

**주요 기능:**
- 대화 히스토리 저장
- 키-값 메모리 저장소
- 컨텍스트 유지

**설치 방법:**
```bash
npm install -g @modelcontextprotocol/server-memory
```

**사용 예시:**
- RAG 실험 결과 저장 (청킹 크기별 성능)
- 프롬프트 템플릿 버전 관리

---

### 6. SQLite MCP ⭐⭐⭐
**왜 필요한가?**
- 벡터 DB 메타데이터 관리
- 실험 결과 저장
- 사용자 피드백 저장

**주요 기능:**
- SQL 쿼리 실행
- 테이블 생성/관리
- 데이터 분석

**설치 방법:**
```bash
npm install -g @modelcontextprotocol/server-sqlite
```

**사용 예시:**
```sql
-- RAG 평가 결과 저장
CREATE TABLE rag_experiments (
    id INTEGER PRIMARY KEY,
    chunk_size INTEGER,
    overlap INTEGER,
    accuracy REAL,
    avg_response_time REAL,
    created_at TIMESTAMP
);
```

---

### 7. GitHub MCP ⭐⭐⭐⭐
**왜 필요한가?**
- LangChain 예제 코드 탐색
- 이슈 및 토론 검색
- 버전별 변경사항 확인

**주요 기능:**
- 저장소 검색
- 파일 읽기
- 이슈/PR 조회

**설치 방법:**
```bash
npm install -g @modelcontextprotocol/server-github
```

**설정:**
1. [GitHub Personal Access Token](https://github.com/settings/tokens) 생성
2. repo 권한 부여
3. MCP 설정에 토큰 추가

**사용 예시:**
- LangChain 최신 커밋 확인
- 특정 기능 구현 예제 찾기
- 버그 이슈 검색

---

## 📦 권장 MCP 조합

### 초보자 (필수 3개)
```json
{
  "mcpServers": {
    "filesystem": {...},
    "brave-search": {...},
    "fetch": {...}
  }
}
```

### 중급자 (필수 + 개발 도구)
```json
{
  "mcpServers": {
    "filesystem": {...},
    "brave-search": {...},
    "fetch": {...},
    "github": {...},
    "sequential-thinking": {...}
  }
}
```

### 고급자 (전체 스택)
```json
{
  "mcpServers": {
    "filesystem": {...},
    "brave-search": {...},
    "fetch": {...},
    "github": {...},
    "sequential-thinking": {...},
    "sqlite": {...},
    "memory": {...}
  }
}
```

---

## 🔧 설정 방법

### Step 1: Claude Code 설정 파일 열기
```bash
# macOS/Linux
~/.config/claude-code/claude_desktop_config.json

# Windows
%APPDATA%\claude-code\claude_desktop_config.json
```

### Step 2: MCP 서버 설정 추가
제공된 `claude_desktop_config.json` 파일을 참고하세요.

### Step 3: Claude Code 재시작
설정 변경 후 Claude Code를 재시작해야 합니다.

---

## 💡 실전 활용 예시

### 예시 1: LangChain 최신 문서 검색 후 코드 작성
```
[Brave Search MCP]
질문: "LangChain ConversationalRetrievalChain 2024 최신 사용법"
→ 최신 문서 링크 발견

[Fetch MCP]
→ 문서 내용 가져오기

[Sequential Thinking MCP]
→ 코드 구조 설계

→ 코드 작성
```

### 예시 2: PDF 처리 파이프라인 구축
```
[Filesystem MCP]
→ 프로젝트 내 PDF 파일 목록 확인

[Sequential Thinking MCP]
→ 최적 청킹 전략 설계

[GitHub MCP]
→ LangChain 예제 코드 참고

→ 파이프라인 구현
```

### 예시 3: RAG 성능 평가 시스템 구축
```
[SQLite MCP]
→ 실험 결과 저장 테이블 생성

[Memory MCP]
→ 각 실험 설정 기록

[Filesystem MCP]
→ 로그 파일 저장

→ 성능 분석 리포트 생성
```

---

## 🎯 LangChain 프로젝트별 추천 MCP

| 프로젝트 유형 | 필수 MCP | 선택 MCP |
|------------|---------|---------|
| **RAG 챗봇 개발** | Filesystem, Brave Search | Memory, SQLite |
| **문서 분석 시스템** | Filesystem, Fetch | Sequential Thinking |
| **오픈소스 기여** | GitHub, Brave Search | Memory |
| **프로덕션 배포** | SQLite, Filesystem | Memory, GitHub |
| **연구/실험** | Sequential Thinking, SQLite | Memory, Brave Search |

---

## ⚙️ 트러블슈팅

### MCP 서버가 연결되지 않을 때
1. 설정 파일 경로 확인
2. JSON 문법 오류 확인 (쉼표, 중괄호)
3. API 키 유효성 확인
4. Claude Code 로그 확인

### MCP 서버가 느릴 때
1. 불필요한 MCP 서버 비활성화
2. 캐싱 설정 확인
3. API 호출 제한 확인

---

## 📚 추가 자료

- [MCP 공식 문서](https://modelcontextprotocol.io/)
- [MCP GitHub 저장소](https://github.com/anthropics/mcp)
- [Claude Code MCP 가이드](https://docs.claude.com/claude-code/mcp)

---

## 🎉 다음 단계

1. `claude_desktop_config.json` 설정 적용
2. Claude Code 재시작
3. Brave Search로 "LangChain RAG tutorial" 검색 테스트
4. Filesystem으로 프로젝트 파일 탐색 테스트
5. 실제 LangChain 프로젝트에 활용

**Happy MCP Configuration! 🚀**