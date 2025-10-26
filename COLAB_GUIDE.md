# Google Colab에서 LangChain RAG 실습 가이드

## 🎯 학습 목표
- LangChain을 이용한 RAG 시스템 구축 경험
- 벡터 DB, 임베딩, LLM 호출의 전 과정 이해
- 실제 PDF 문서로 Q&A 시스템 만들기

## 📚 학습 로드맵

### Phase 1: 기초 세팅 및 개념 이해 (30분)
1. 환경 설정 및 라이브러리 설치
2. OpenAI API 키 설정
3. 간단한 LLM 호출 테스트

### Phase 2: 문서 처리 파이프라인 (45분)
1. PDF 로더로 문서 읽기
2. 텍스트 청킹(분할) 실습
3. 임베딩 생성 및 벡터 DB 저장

### Phase 3: RAG 시스템 구축 (45분)
1. 유사도 검색 테스트
2. 프롬프트 템플릿 작성
3. 전체 Q&A 체인 구성

### Phase 4: 고급 기능 및 최적화 (60분)
1. 다양한 청킹 전략 비교
2. 하이브리드 검색 구현
3. 응답 품질 평가

## 🚀 시작하기

### Step 1: Colab 노트북 생성
1. [Google Colab](https://colab.research.google.com/) 접속
2. 새 노트북 생성
3. GPU 런타임 설정 (선택사항)
   - 런타임 → 런타임 유형 변경 → T4 GPU

### Step 2: 필수 라이브러리 설치

```python
# 첫 번째 셀: 라이브러리 설치
!pip install -q langchain langchain-community langchain-openai
!pip install -q chromadb
!pip install -q pypdf
!pip install -q tiktoken
!pip install -q sentence-transformers

# 설치 확인
import langchain
print(f"LangChain version: {langchain.__version__}")
```

### Step 3: API 키 설정

```python
# 두 번째 셀: API 키 설정
import os
from google.colab import userdata

# Colab Secrets에서 API 키 가져오기
# (좌측 사이드바 🔑 아이콘에서 설정)
try:
    OPENAI_API_KEY = userdata.get('OPENAI_API_KEY')
except:
    # 또는 직접 입력 (보안 주의!)
    OPENAI_API_KEY = input("OpenAI API Key를 입력하세요: ")

os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
print("✅ API 키 설정 완료")
```

## 📝 실습 시나리오

### 시나리오 1: 간단한 텍스트 Q&A 봇
**목표**: 텍스트 데이터로 간단한 RAG 시스템 구축

```python
# Step 1: 간단한 텍스트 데이터 준비
from langchain.docstore.document import Document

docs = [
    Document(page_content="크래프톤 정글은 6개월간 진행되는 무료 부트캠프입니다."),
    Document(page_content="크래프톤 정글은 소프트웨어 엔지니어 양성 프로그램입니다."),
    Document(page_content="크래프톤 정글 10기는 2024년에 시작되었습니다.")
]

# Step 2: 임베딩 및 벡터 DB 생성
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma

embeddings = OpenAIEmbeddings()
vectorstore = Chroma.from_documents(docs, embeddings)

# Step 3: 검색 테스트
query = "크래프톤 정글은 무엇인가요?"
results = vectorstore.similarity_search(query, k=2)

for i, doc in enumerate(results):
    print(f"\n결과 {i+1}: {doc.page_content}")
```

### 시나리오 2: PDF 문서 Q&A 시스템
**목표**: 실제 PDF를 업로드하고 RAG 시스템 구축

```python
# Step 1: PDF 업로드
from google.colab import files
uploaded = files.upload()  # PDF 파일 선택

# Step 2: PDF 로드
from langchain.document_loaders import PyPDFLoader

pdf_path = list(uploaded.keys())[0]
loader = PyPDFLoader(pdf_path)
pages = loader.load()

print(f"총 {len(pages)} 페이지 로드됨")
print(f"첫 페이지 내용:\n{pages[0].page_content[:200]}...")

# Step 3: 텍스트 분할
from langchain.text_splitter import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    length_function=len
)

chunks = text_splitter.split_documents(pages)
print(f"총 {len(chunks)}개 청크 생성됨")

# Step 4: 벡터 DB 생성
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=OpenAIEmbeddings()
)

# Step 5: RAG 체인 생성
from langchain.chains import RetrievalQA
from langchain.chat_models import ChatOpenAI

llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0)

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    return_source_documents=True
)

# Step 6: 질문하기
def ask_question(question):
    result = qa_chain({"query": question})
    print(f"질문: {question}")
    print(f"답변: {result['result']}\n")
    print("참고 문서:")
    for i, doc in enumerate(result['source_documents']):
        print(f"{i+1}. {doc.page_content[:100]}...")
    print("-" * 80)

# 질문 예시
ask_question("이 문서의 주요 내용은 무엇인가요?")
```

### 시나리오 3: 무료 임베딩 모델 사용 (비용 절감)
**목표**: OpenAI API 없이 Sentence-Transformers 사용

```python
from langchain.embeddings import HuggingFaceEmbeddings

# 한국어 지원 임베딩 모델
embeddings = HuggingFaceEmbeddings(
    model_name="jhgan/ko-sroberta-multitask",
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': True}
)

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings
)

print("✅ 무료 임베딩 모델로 벡터 DB 생성 완료")
```

## 🔧 고급 실습

### 1. 커스텀 프롬프트 템플릿

```python
from langchain.prompts import PromptTemplate

template = """
당신은 문서 분석 전문가입니다.
아래 컨텍스트를 바탕으로 질문에 답변하세요.

컨텍스트:
{context}

질문: {question}

답변 규칙:
1. 컨텍스트에 없는 내용은 추측하지 마세요
2. 구체적인 숫자나 날짜는 정확히 인용하세요
3. 답변은 3문장 이내로 간결하게 작성하세요

답변:
"""

prompt = PromptTemplate(
    template=template,
    input_variables=["context", "question"]
)

# 프롬프트 적용
from langchain.chains import RetrievalQA

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(),
    chain_type_kwargs={"prompt": prompt}
)
```

### 2. 청킹 전략 비교

```python
def compare_chunking_strategies(text):
    strategies = {
        "고정 크기": RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=0
        ),
        "오버랩 포함": RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        ),
        "작은 청크": RecursiveCharacterTextSplitter(
            chunk_size=200,
            chunk_overlap=20
        )
    }

    for name, splitter in strategies.items():
        chunks = splitter.split_documents([Document(page_content=text)])
        print(f"{name}: {len(chunks)}개 청크 생성")
```

### 3. 검색 결과 시각화

```python
import pandas as pd

def visualize_search_results(query, k=5):
    results = vectorstore.similarity_search_with_score(query, k=k)

    data = []
    for doc, score in results:
        data.append({
            "유사도": f"{1-score:.3f}",
            "내용": doc.page_content[:100] + "...",
            "메타데이터": str(doc.metadata)
        })

    df = pd.DataFrame(data)
    return df

# 사용 예시
query = "크래프톤 정글이란?"
df = visualize_search_results(query)
display(df)
```

## 💡 실습 팁

### 1. API 비용 절감
- **개발 단계**: Sentence-Transformers (무료)
- **프로덕션**: OpenAI Embeddings (유료, 고품질)
- GPT-3.5-turbo 사용 (GPT-4 대비 저렴)

### 2. 성능 최적화
```python
# 배치 임베딩으로 속도 향상
embeddings = OpenAIEmbeddings(
    chunk_size=1000  # 한 번에 처리할 텍스트 수
)

# 캐싱으로 중복 호출 방지
from langchain.cache import InMemoryCache
import langchain
langchain.llm_cache = InMemoryCache()
```

### 3. 디버깅
```python
# 중간 과정 확인
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectorstore.as_retriever(),
    return_source_documents=True,
    verbose=True  # 상세 로그 출력
)
```

## 📊 평가 및 개선

### 검색 품질 평가

```python
def evaluate_retrieval(test_cases):
    """
    test_cases: [{"query": "질문", "expected": "기대 키워드"}, ...]
    """
    for case in test_cases:
        results = vectorstore.similarity_search(case["query"], k=3)

        relevant = any(case["expected"] in doc.page_content
                      for doc in results)

        print(f"질문: {case['query']}")
        print(f"기대 키워드: {case['expected']}")
        print(f"관련 문서 검색: {'✅' if relevant else '❌'}\n")

# 테스트
test_cases = [
    {"query": "크래프톤 정글 기간은?", "expected": "6개월"},
    {"query": "정글 10기는 언제 시작?", "expected": "2024"}
]

evaluate_retrieval(test_cases)
```

## 🎓 다음 단계

### 1. Streamlit으로 UI 만들기
```python
# Colab에서 Streamlit 실행
!pip install streamlit pyngrok

# app.py 작성 후
!streamlit run app.py & npx localtunnel --port 8501
```

### 2. 다양한 데이터 소스 연동
- CSV, Excel 파일
- 웹 페이지 크롤링
- YouTube 자막

### 3. 멀티모달 RAG
- 이미지 + 텍스트
- 오디오 + 텍스트

## 🔗 참고 자료

- [LangChain Tutorials](https://python.langchain.com/docs/tutorials/)
- [Colab에서 API 키 안전하게 관리하기](https://cloud.google.com/colab/docs/secrets)
- [한국어 임베딩 모델 비교](https://github.com/BM-K/Sentence-Embedding-is-all-you-need)

## ⚠️ 주의사항

1. **API 키 보안**
   - 노트북 공유 시 API 키 노출 주의
   - Colab Secrets 기능 활용

2. **비용 관리**
   - OpenAI API 사용량 모니터링
   - 개발 시 작은 데이터셋으로 테스트

3. **Colab 제한사항**
   - 세션 타임아웃 (12시간)
   - 메모리 제한 (GPU: 15GB, CPU: 12GB)
   - 벡터 DB는 휘발성 (세션 종료 시 삭제)

## 🎯 실습 체크리스트

- [ ] LangChain 설치 및 기본 설정
- [ ] 간단한 텍스트로 RAG 구축
- [ ] PDF 문서 로드 및 청킹
- [ ] 벡터 DB 생성 및 검색
- [ ] 전체 Q&A 체인 구성
- [ ] 커스텀 프롬프트 작성
- [ ] 무료 임베딩 모델 테스트
- [ ] 검색 품질 평가

---

**준비되셨나요? 이제 `langchain_tutorial.ipynb` 노트북으로 실습을 시작하세요!**