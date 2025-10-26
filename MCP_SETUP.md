# MCP 설정 단계별 가이드

## 🚀 빠른 시작 (5분)

### Step 1: Claude Code 설정 파일 위치 확인

**macOS/Linux:**
```bash
~/.config/claude-code/claude_desktop_config.json
```

**Windows:**
```
%APPDATA%\claude-code\claude_desktop_config.json
```

### Step 2: 설정 파일 백업 (선택사항)
```bash
# 기존 설정 파일 백업
cp ~/.config/claude-code/claude_desktop_config.json \
   ~/.config/claude-code/claude_desktop_config.json.backup
```

### Step 3: 제공된 설정 파일 복사

**macOS/Linux:**
```bash
# 이 프로젝트의 설정 파일을 Claude Code 설정 디렉토리로 복사
cp claude_desktop_config.json ~/.config/claude-code/claude_desktop_config.json
```

**Windows (PowerShell):**
```powershell
Copy-Item claude_desktop_config.json "$env:APPDATA\claude-code\claude_desktop_config.json"
```

### Step 4: API 키 설정 (필요한 경우)

#### Brave Search API 키 (선택사항)
1. [Brave Search API](https://brave.com/search/api/) 접속
2. 계정 생성 (무료 플랜: 월 2,000 쿼리)
3. API 키 발급
4. 설정 파일에서 `YOUR_BRAVE_API_KEY_HERE`를 실제 키로 교체

```json
"brave-search": {
  "env": {
    "BRAVE_API_KEY": "BSA_xxxxxxxxxxxxxxxxxxxxx"
  }
}
```

#### GitHub Personal Access Token (선택사항)
1. [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens) 접속
2. "Generate new token (classic)" 클릭
3. 권한 선택:
   - `repo` (저장소 읽기)
   - `read:org` (조직 정보 읽기, 선택)
4. 토큰 생성 및 복사
5. 설정 파일에서 `YOUR_GITHUB_TOKEN_HERE`를 실제 토큰으로 교체

```json
"github": {
  "env": {
    "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_xxxxxxxxxxxxxxxxxxxxx"
  }
}
```

### Step 5: Claude Code 재시작
설정 변경 후 Claude Code를 완전히 종료하고 다시 시작합니다.

---

## 🧪 설정 확인 방법

Claude Code를 재시작한 후 다음 명령어로 테스트하세요:

### 1. Filesystem MCP 테스트
```
Claude에게 물어보기:
"현재 프로젝트 디렉토리에 어떤 파일들이 있나요?"
```

### 2. Brave Search MCP 테스트 (API 키 설정 시)
```
Claude에게 물어보기:
"Brave Search를 사용해서 'LangChain RAG tutorial 2024'를 검색해주세요"
```

### 3. Sequential Thinking MCP 테스트
```
Claude에게 물어보기:
"Sequential Thinking을 사용해서 RAG 시스템 설계를 단계별로 분석해주세요"
```

---

## 🎯 상황별 설정 가이드

### 상황 1: 최소 설정 (API 키 없이)
Brave Search와 GitHub MCP를 비활성화하고 나머지만 사용:

```json
{
  "mcpServers": {
    "filesystem": { ... },
    "fetch": { ... },
    "sequential-thinking": { ... },
    "memory": { ... },
    "sqlite": { ... }
  }
}
```

### 상황 2: 검색 중심 설정
Brave Search를 활성화하고 API 키만 설정:

```json
{
  "mcpServers": {
    "filesystem": { ... },
    "brave-search": {
      "env": {
        "BRAVE_API_KEY": "YOUR_ACTUAL_KEY"
      }
    },
    "fetch": { ... }
  }
}
```

### 상황 3: 개발자 전용 설정
GitHub, SQLite 포함 전체 설정:

```json
{
  "mcpServers": {
    "filesystem": { ... },
    "brave-search": { ... },
    "fetch": { ... },
    "sequential-thinking": { ... },
    "github": { ... },
    "memory": { ... },
    "sqlite": { ... }
  }
}
```

---

## 📂 경로 커스터마이징

### Filesystem MCP 경로 변경
프로젝트 디렉토리가 다른 경우:

```json
"filesystem": {
  "args": [
    "-y",
    "@modelcontextprotocol/server-filesystem",
    "/YOUR/CUSTOM/PATH/TO/PROJECT"
  ]
}
```

### SQLite DB 경로 변경
데이터베이스 저장 위치 변경:

```json
"sqlite": {
  "args": [
    "-y",
    "@modelcontextprotocol/server-sqlite",
    "--db-path",
    "/YOUR/CUSTOM/PATH/experiments.db"
  ]
}
```

---

## 🔧 고급 설정

### 환경 변수 사용 (보안 강화)
API 키를 설정 파일에 직접 넣는 대신 환경 변수 사용:

**Step 1: 환경 변수 설정**
```bash
# macOS/Linux (~/.zshrc 또는 ~/.bashrc에 추가)
export BRAVE_API_KEY="BSA_xxxxxxxxxxxxxxxxxxxxx"
export GITHUB_PERSONAL_ACCESS_TOKEN="ghp_xxxxxxxxxxxxxxxxxxxxx"
```

**Step 2: 설정 파일 수정**
```json
"brave-search": {
  "env": {
    "BRAVE_API_KEY": "${BRAVE_API_KEY}"
  }
}
```

### 타임아웃 설정
MCP 서버 응답 시간 제한:

```json
"brave-search": {
  "timeout": 30000,  // 30초
  "env": { ... }
}
```

---

## ⚠️ 트러블슈팅

### 문제 1: MCP 서버가 활성화되지 않음
**증상:** Claude가 MCP 도구를 사용하지 않음

**해결책:**
1. 설정 파일 경로 확인
2. JSON 문법 오류 확인 (쉼표, 중괄호)
3. Claude Code 완전히 재시작
4. Claude Code 로그 확인:
   ```bash
   # macOS
   ~/Library/Logs/Claude/

   # Windows
   %APPDATA%\Claude\logs
   ```

### 문제 2: API 키 오류
**증상:** "Invalid API key" 또는 "Unauthorized"

**해결책:**
1. API 키 형식 확인 (앞뒤 공백 제거)
2. API 키 유효성 확인 (만료 여부)
3. API 사용 한도 확인

### 문제 3: 경로 오류
**증상:** "Path not found" 또는 파일 접근 불가

**해결책:**
1. 경로가 절대 경로인지 확인
2. 디렉토리 존재 여부 확인
3. 파일 권한 확인
   ```bash
   ls -la /path/to/directory
   ```

### 문제 4: Node.js 오류
**증상:** "npx not found" 또는 "command not found"

**해결책:**
1. Node.js 설치 확인
   ```bash
   node --version
   npm --version
   ```
2. Node.js 재설치 (필요 시)
   - [Node.js 공식 사이트](https://nodejs.org/)에서 LTS 버전 다운로드

---

## 📊 MCP 서버 상태 확인

### 활성화된 MCP 확인
Claude Code에서 다음과 같이 확인:
```
Claude에게 물어보기:
"현재 활성화된 MCP 서버 목록을 알려주세요"
```

### MCP 성능 모니터링
```bash
# macOS에서 npx 프로세스 확인
ps aux | grep npx

# 메모리 사용량 확인
top -pid <npx_process_id>
```

---

## 🎓 학습 로드맵

### 1주차: 기본 설정
- [ ] Filesystem MCP 설정 및 테스트
- [ ] Fetch MCP로 웹 리소스 가져오기
- [ ] Memory MCP로 간단한 메모 저장

### 2주차: 검색 기능
- [ ] Brave Search API 키 발급
- [ ] Brave Search MCP 설정
- [ ] LangChain 최신 정보 검색 실습

### 3주차: 개발 도구
- [ ] GitHub Personal Access Token 발급
- [ ] GitHub MCP로 LangChain 저장소 탐색
- [ ] Sequential Thinking으로 복잡한 문제 해결

### 4주차: 데이터베이스
- [ ] SQLite MCP 설정
- [ ] 실험 결과 저장 테이블 생성
- [ ] RAG 성능 데이터 분석

---

## 🔗 유용한 링크

- [MCP 공식 문서](https://modelcontextprotocol.io/)
- [Claude Code MCP 가이드](https://docs.claude.com/claude-code/mcp)
- [MCP GitHub 저장소](https://github.com/anthropics/mcp)
- [Brave Search API 문서](https://brave.com/search/api/)
- [GitHub API 문서](https://docs.github.com/en/rest)

---

## 📝 체크리스트

설정 완료 후 다음 항목을 확인하세요:

- [ ] Claude Code 설정 파일 위치 확인
- [ ] `claude_desktop_config.json` 복사 완료
- [ ] Filesystem MCP 경로 설정 확인
- [ ] (선택) Brave Search API 키 설정
- [ ] (선택) GitHub Token 설정
- [ ] Claude Code 재시작
- [ ] Filesystem MCP 테스트 성공
- [ ] 프로젝트 파일 탐색 가능
- [ ] MCP 도구가 Claude 응답에 사용됨

---

**설정 완료! 이제 MCP를 활용한 효율적인 LangChain 개발을 시작하세요! 🚀**

## 💡 다음 단계

1. `COLAB_GUIDE.md`를 참고하여 Colab에서 LangChain 실습 시작
2. `langchain_tutorial.py`의 코드를 단계별로 실행
3. MCP를 활용하여 LangChain 최신 문서 검색
4. 실제 프로젝트에 RAG 시스템 적용

**Happy Coding! 🎉**