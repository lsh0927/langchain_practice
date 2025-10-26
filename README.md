# LangChain RAG 시스템 아키텍처 가이드

## 📌 시스템 개요

LangChain을 활용한 RAG(Retrieval Augmented Generation) 시스템은 기존 LLM의 한계를 극복하고 사용자 맞춤형 지식 베이스를 구축하는 프레임워크입니다.

### 왜 RAG가 필요한가?
- **시간적 한계**: Public LLM은 학습 시점까지의 데이터만 알고 있음
- **도메인 한계**: 특정 기업/조직의 내부 문서나 전문 지식 부족
- **할루시네이션 방지**: 실제 데이터를 기반으로 한 정확한 답변 생성

## 🏗️ 전체 아키텍처 플로우

```
┌─────────────────────────────────────────────────────────────────┐
│                         사용자 인터페이스                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   1. 질의 입력    │
                    └────────┬────────┘
                             │
                ┌────────────▼────────────┐
                │  2. 질의 전처리 및 임베딩    │
                └────────────┬────────────┘
                             │
         ┌───────────────────┴───────────────────┐
         │                                       │
    ┌────▼────┐                          ┌──────▼──────┐
    │ Vector  │◄─────────────────────────│  3. 문서     │
    │   DB    │                          │   로더       │
    └────┬────┘                          └──────┬──────┘
         │                                       │
         │                              ┌────────▼────────┐
         │                              │ 4. 텍스트 분할     │
         │                              └────────┬────────┘
         │                                       │
         │                              ┌────────▼────────┐
         │                              │  5. 임베딩 생성    │
         │                              └────────┬────────┘
         │                                       │
         └───────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │ 6. 유사도 검색     │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ 7. 컨텍스트 생성   │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ 8. 프롬프트 구성    │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │   9. LLM 호출    │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  10. 응답 후처리   │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │   최종 응답 반환   │
                    └─────────────────┘
```

## 📋 단계별 상세 설명

### 1. 질의 입력 (Query Input)
**목적**: 사용자로부터 자연어 질문 수신
- **Input**: 사용자의 자연어 질문 (string)
- **Output**: 검증된 질의 텍스트 (string)
- **예시**:
  ```python
  query = "2024년 회사 매출은 얼마인가요?"
  ```

### 2. 질의 전처리 및 임베딩 (Query Processing & Embedding)
**목적**: 질의를 벡터 검색이 가능한 형태로 변환
- **Input**: 질의 텍스트 (string)
- **Process**:
  - 텍스트 정규화 (소문자 변환, 특수문자 처리)
  - 토큰화
  - 임베딩 모델을 통한 벡터 변환
- **Output**: 질의 벡터 (numpy array, 일반적으로 384~1536 차원)
- **사용 모델**: OpenAI Embeddings, Sentence-Transformers 등




```
구분                  	API 호출	비용	보안성	속도	설치 여부
OpenAI Embedding	        ✅	   유료	 낮음 	빠름	  X
Sentence-Transformer	    ❌	   무료	 높음	  느림	  O (모델 다운로드 필요)
```


- **예시**:
  ```python
  # Input
  query = "2024년 회사 매출은 얼마인가요?"

  # Output (OpenAI ada-002 기준 1536차원)
  query_embedding = [0.0023, -0.0156, 0.0089, ...] # 1536개의 실수
  ```

### 3. 문서 로더 (Document Loader)
**목적**: 다양한 형식의 문서를 시스템에 로드
- **Input**: 다양한 파일 형식
  - PDF, DOCX, TXT, CSV
  - HTML, Markdown
  - 이미지 (OCR 필요)
  - 오디오/비디오 (STT 필요)
- **Output**: 구조화된 Document 객체 리스트
- **예시**:
  ```python
  documents = [
      Document(
          page_content="2024년 연간 매출은 1조 2천억원...",
          metadata={"source": "annual_report_2024.pdf", "page": 15}
      ),
      ...
  ]
  ```

### 4. 텍스트 분할 (Text Splitting/Chunking)
**LangChain 자체 기능로 제공됩니다. (내부적으로 Python 코드)**

**목적**: 긴 문서를 검색 가능한 크기로 분할
- **Input**: Document 객체 리스트
- **Process**:
  - 청크 크기 설정 (일반적으로 500~2000 토큰)
  - 오버랩 설정 (문맥 유지를 위해 10~20%)
  - 의미 단위 유지 (문장, 단락 경계 고려)
- **Output**: 분할된 Document 청크 리스트
- **예시**:
  ```python
  chunks = [
      Document(
          page_content="2024년 1분기 매출은 3000억원으로...", # 500 토큰
          metadata={"source": "annual_report_2024.pdf", "page": 15, "chunk": 1}
      ),
      Document(
          page_content="전년 동기 대비 15% 증가했습니다...", # 500 토큰
          metadata={"source": "annual_report_2024.pdf", "page": 15, "chunk": 2}
      ),
  ]
  ```

### 5. 임베딩 생성 (Embedding Generation)
**목적**: 텍스트 청크를 벡터로 변환
- **Input**: 텍스트 청크 리스트
- **Process**: 각 청크를 임베딩 모델에 통과
- **Output**: 벡터 리스트 + 메타데이터
- **예시**:
  ```python
  embeddings = [
      {
          "vector": [0.0012, -0.0234, ...],  # 1536 차원
          "text": "2024년 1분기 매출은 3000억원으로...",
          "metadata": {...}
      },
      ...
  ]
  ```

### 6. 유사도 검색 (Similarity Search)
**목적**: 질의와 가장 관련있는 문서 청크 검색
- **Input**:
  - 질의 벡터
  - 검색할 청크 수 (k, 일반적으로 3~10)
- **Process**:
  - 코사인 유사도 계산
  - Top-k 청크 선택
- **Output**: 관련성 높은 청크 리스트
- **예시**:
  ```python
  relevant_chunks = [
      {"text": "2024년 연간 매출은 1조 2천억원...", "score": 0.95},
      {"text": "2024년 4분기 매출 전망은...", "score": 0.87},
      {"text": "2023년 대비 매출 성장률은...", "score": 0.82}
  ]
  ```

### 7. 컨텍스트 생성 (Context Building)
**목적**: 검색된 청크들을 LLM이 이해할 수 있는 컨텍스트로 조합
- **Input**: 관련 청크 리스트
- **Process**:
  - 청크 순서 정렬 (관련도, 시간순 등)
  - 중복 제거
  - 컨텍스트 길이 제한 고려
- **Output**: 통합된 컨텍스트 텍스트
- **예시**:
  ```python
  context = """
  참고 문서 1: 2024년 연간 매출은 1조 2천억원으로 전년 대비 20% 증가했습니다.
  참고 문서 2: 2024년 4분기 매출 전망은 3500억원으로 예상됩니다.
  참고 문서 3: 2023년 대비 매출 성장률은 모든 사업부에서 두 자릿수를 기록했습니다.
  """
  ```

### 8. 프롬프트 구성 (Prompt Engineering)
**목적**: LLM에게 효과적인 지시사항과 컨텍스트 제공
- **Input**:
  - 원본 질의
  - 컨텍스트
  - 시스템 지시사항
- **Process**: 프롬프트 템플릿 적용
- **Output**: 완성된 프롬프트
- **예시**:
  ```python
  prompt = """
  당신은 회사 재무 정보를 분석하는 전문가입니다.
  아래 참고 문서를 바탕으로 질문에 답변해주세요.

  참고 문서:
  {context}

  질문: {query}

  답변 시 주의사항:
  - 참고 문서에 없는 내용은 추측하지 마세요
  - 숫자는 정확히 인용하세요
  - 출처를 명시하세요

  답변:
  """
  ```

### 9. LLM 호출 (LLM Invocation)
**목적**: 프롬프트를 바탕으로 답변 생성
- **Input**: 완성된 프롬프트
- **Process**:
  - LLM 선택 (GPT-4, Claude, Llama 등)
  - 파라미터 설정 (temperature, max_tokens 등)
  - API 호출
- **Output**: LLM 생성 텍스트
- **예시**:
  ```python
  llm_config = {
      "model": "gpt-4",
      "temperature": 0.1,  # 낮을수록 일관된 답변
      "max_tokens": 500
  }

  response = "2024년 회사의 연간 매출은 1조 2천억원입니다.
             이는 전년 대비 20% 증가한 수치이며..."
  ```

### 10. 응답 후처리 (Response Post-processing)
**목적**: LLM 응답을 사용자 친화적으로 가공
- **Input**: LLM 원본 응답
- **Process**:
  - 인용 출처 추가
  - 형식 정리
  - 팩트 체크 (선택적)
- **Output**: 최종 응답
- **예시**:
  ```python
  final_response = {
      "answer": "2024년 회사의 연간 매출은 1조 2천억원입니다.",
      "sources": ["annual_report_2024.pdf - page 15"],
      "confidence": 0.95
  }
  ```

## 🔧 핵심 구성 요소

### Vector Database
- **Chroma**: 오픈소스, 경량, 개발 환경 적합
- **Pinecone**: 클라우드 기반, 확장성 우수
- **Weaviate**: GraphQL 지원, 하이브리드 검색
- **FAISS**: Facebook 개발, 대규모 처리 최적화

### Embedding Models
- **OpenAI Embeddings**: ada-002 (1536차원)
- **Sentence-Transformers**: 오픈소스, 다국어 지원
- **Cohere Embeddings**: 다국어 최적화
- **Custom Embeddings**: 도메인 특화 학습

### LLM Options
- **OpenAI**: GPT-4, GPT-3.5-turbo
- **Anthropic**: Claude 3
- **Google**: Gemini Pro
- **Open Source**: Llama 2, Mistral

## 🎯 최적화 전략

### 1. 청킹 전략
- **고정 크기**: 균일한 토큰 수로 분할
- **의미 기반**: 문단, 섹션 단위 분할
- **재귀적 분할**: 계층적 구조 유지

### 2. 검색 개선
- **하이브리드 검색**: 벡터 + 키워드 검색 조합
- **리랭킹**: 검색 결과 재정렬
- **메타데이터 필터링**: 날짜, 소스 등으로 필터

### 3. 프롬프트 최적화
- **Few-shot 예시**: 원하는 답변 형식 제시
- **Chain-of-Thought**: 단계별 추론 유도
- **역할 설정**: LLM에 전문가 역할 부여

## 📊 평가 메트릭

### 검색 품질
- **Precision@k**: 상위 k개 결과의 정확도
- **Recall@k**: 관련 문서 검색률
- **MRR (Mean Reciprocal Rank)**: 첫 번째 관련 문서 순위

### 생성 품질
- **BLEU Score**: 참조 답변과 유사도
- **ROUGE Score**: 요약 품질 평가
- **Human Evaluation**: 실제 사용자 평가

## 🚀 구현 예제 (Python)

```python
from langchain.document_loaders import PDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.llms import OpenAI

# 1. 문서 로드
loader = PDFLoader("documents/annual_report_2024.pdf")
documents = loader.load()

# 2. 텍스트 분할
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = text_splitter.split_documents(documents)

# 3. 임베딩 및 벡터 DB 생성
embeddings = OpenAIEmbeddings()
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings
)

# 4. 검색 체인 생성
qa_chain = RetrievalQA.from_chain_type(
    llm=OpenAI(temperature=0),
    chain_type="stuff",
    retriever=vectorstore.as_retriever(
        search_kwargs={"k": 3}
    )
)

# 5. 질의 응답
query = "2024년 회사 매출은 얼마인가요?"
response = qa_chain.run(query)
print(response)
```

## 🎨 LangFlow와 같은 No-Code 서비스 구현 방향

### 핵심 기능
1. **드래그 앤 드롭 인터페이스**: 각 컴포넌트를 시각적으로 연결
2. **실시간 미리보기**: 파이프라인 결과 즉시 확인
3. **템플릿 제공**: 일반적인 사용 사례별 템플릿
4. **다중 LLM 지원**: 여러 LLM 성능 비교

### 구현 아키텍처
```
Frontend (React/Vue)
    ↓
API Gateway
    ↓
Workflow Engine (LangChain)
    ↓
Resource Manager
    ├── Vector DB
    ├── LLM APIs
    └── Storage
```


# 🧩 LangChain RAG Pipeline 구성 단계 요약

RAG(Retrieval-Augmented Generation)은 LLM이 외부 지식을 활용할 수 있도록  
**문서 임베딩 → 검색 → 응답 생성** 과정을 거치는 파이프라인입니다.  
아래는 각 단계를 백엔드 관점에서 정리한 표입니다.

| 단계 | 설명 | 구현 기술 | API 여부 | 비용 발생 | 백엔드 중요도 |
|------|------|-----------|----------|-----------|----------------|
| **1. 임베딩(Embedding)** | 텍스트를 벡터로 변환하여 의미를 수치화 | OpenAI / Sentence-Transformer | ✅ / ❌ | ✅ / ❌ | 중 |
| **2. 텍스트 분할(Splitting)** | 문서를 일정 길이로 나누어 검색 효율 향상 | LangChain `TextSplitter` | ❌ | ❌ | 중 |
| **3. 문서 임베딩(Document Embedding)** | 분할된 문서 조각들을 벡터로 변환 후 저장 | 위와 동일 | ✅ / ❌ | ✅ / ❌ | 중 |
| **4. 유사도 검색(Similarity Search)** | 쿼리 벡터와 문서 벡터 간의 유사도 계산 | Chroma / Pinecone / FAISS | ❌ / ✅ | ❌ / ✅ | **높음** |
| **5. 프롬프트 구성(Prompting)** | 검색된 문서를 LLM에 넣기 위한 입력 템플릿 구성 | LangChain `PromptTemplate` | ❌ | ❌ | 중 |
| **6. LLM 호출(Generation)** | 실제 답변을 생성하는 단계 | GPT / Claude API | ✅ | ✅ | **높음** |
| **7. 전체 관리(RAG Pipeline)** | 위 모든 단계를 제어 및 통합 관리 | **백엔드 서버 (Spring / NestJS 등)** | - | - | 🚨 **필수** |

---

## 💡 핵심 정리

- **1~3단계**는 데이터 준비 과정 (Knowledge Base 구축)
- **4단계**는 검색 엔진 역할 (Vector DB)
- **5~6단계**는 답변 생성 단계 (LLM 중심)
- **7단계**는 모든 로직을 연결·조정하는 **백엔드 핵심 계층**

---

## 🧠 추가 팁

- **Query 임베딩과 Document 임베딩은 반드시 같은 모델**을 사용해야 합니다.  
  → 같은 벡터 공간에서만 유사도 계산이 가능하기 때문입니다.
- **비용 최적화**:  
  - OpenAI Embedding → 저렴하지만 API 호출당 과금  
  - SentenceTransformer → 무료지만 서버 부하 존재
- **운영 환경**:  
  - 로컬 실험 → Chroma + SentenceTransformer  
  - 프로덕션 → Pinecone + OpenAI Embedding 조합 추천

---




## ⚠️ 주의사항

### 1. 데이터 보안
- 민감한 정보 마스킹
- 접근 권한 관리
- 암호화 저장

### 2. 비용 관리
- API 호출 최적화
- 캐싱 전략
- 청크 크기 최적화

### 3. 성능 고려사항
- 비동기 처리
- 배치 임베딩
- 인덱싱 최적화

## 📚 추가 학습 자료

- [LangChain Documentation](https://python.langchain.com/)
- [OpenAI Embeddings Guide](https://platform.openai.com/docs/guides/embeddings)
- [Vector Database Comparison](https://github.com/erikbern/ann-benchmarks)
- [RAG Paper](https://arxiv.org/abs/2005.11401)

## 🏁 다음 단계

1. **PoC 개발**: 간단한 문서 QA 시스템 구축
2. **평가 시스템**: 성능 측정 및 개선
3. **UI/UX 개발**: 사용자 인터페이스 구현
4. **스케일링**: 대용량 처리 최적화
5. **배포**: 프로덕션 환경 구축

---

*이 문서는 LangChain 기반 RAG 시스템의 기본 아키텍처를 설명합니다. 실제 구현 시에는 사용 사례와 요구사항에 따라 세부 사항이 달라질 수 있습니다.*