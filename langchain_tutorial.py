"""
LangChain RAG 시스템 실습 코드
Google Colab에서 각 섹션을 순서대로 실행하세요
"""

# =============================================================================
# 📦 SECTION 1: 환경 설정 (5분)
# =============================================================================

print("=" * 80)
print("SECTION 1: 라이브러리 설치 및 환경 설정")
print("=" * 80)

# 필수 라이브러리 설치 (Colab에서 실행)
"""
!pip install -q langchain langchain-community langchain-openai
!pip install -q chromadb
!pip install -q pypdf
!pip install -q tiktoken
!pip install -q sentence-transformers
!pip install -q openai
"""

# 라이브러리 임포트
import os
import warnings
warnings.filterwarnings('ignore')

# API 키 설정
print("\n🔑 API 키 설정")
print("-" * 80)

# 방법 1: Colab Secrets 사용 (권장)
try:
    from google.colab import userdata
    OPENAI_API_KEY = userdata.get('OPENAI_API_KEY')
    print("✅ Colab Secrets에서 API 키를 가져왔습니다")
except:
    # 방법 2: 직접 입력
    OPENAI_API_KEY = input("OpenAI API Key를 입력하세요: ")
    print("✅ API 키가 설정되었습니다")

os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

# 설치 확인
import langchain
print(f"\n✅ LangChain 버전: {langchain.__version__}")


# =============================================================================
# 🧪 SECTION 2: LLM 기본 테스트 (5분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 2: LLM 기본 동작 테스트")
print("=" * 80)

from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage

# LLM 초기화
llm = ChatOpenAI(
    model_name="gpt-3.5-turbo",
    temperature=0.7
)

# 간단한 테스트
test_message = "LangChain이 무엇인지 한 문장으로 설명해주세요."
response = llm.invoke([HumanMessage(content=test_message)])

print(f"\n질문: {test_message}")
print(f"답변: {response.content}")
print("\n✅ LLM 연결 성공!")


# =============================================================================
# 📄 SECTION 3: 간단한 텍스트로 RAG 구축 (15분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 3: 텍스트 데이터로 RAG 시스템 구축")
print("=" * 80)

from langchain.schema import Document
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma

# Step 1: 샘플 데이터 준비
print("\n📝 Step 1: 샘플 데이터 준비")
print("-" * 80)

sample_docs = [
    Document(
        page_content="크래프톤 정글은 6개월간 진행되는 무료 소프트웨어 엔지니어 양성 부트캠프입니다.",
        metadata={"source": "jungle_info", "topic": "overview"}
    ),
    Document(
        page_content="크래프톤 정글 10기는 2024년 9월에 시작되었으며, 약 100명의 교육생이 참여하고 있습니다.",
        metadata={"source": "jungle_info", "topic": "schedule"}
    ),
    Document(
        page_content="크래프톤 정글의 커리큘럼은 알고리즘, 시스템 프로그래밍, 웹 개발, 프로젝트로 구성됩니다.",
        metadata={"source": "jungle_info", "topic": "curriculum"}
    ),
    Document(
        page_content="크래프톤 정글은 서울 강남구에 위치한 크래프톤 타워에서 진행됩니다.",
        metadata={"source": "jungle_info", "topic": "location"}
    ),
    Document(
        page_content="크래프톤 정글 교육생들은 24시간 이용 가능한 학습 공간과 식사를 제공받습니다.",
        metadata={"source": "jungle_info", "topic": "benefits"}
    )
]

print(f"총 {len(sample_docs)}개의 문서 준비 완료")
for i, doc in enumerate(sample_docs, 1):
    print(f"{i}. {doc.page_content[:50]}...")

# Step 2: 임베딩 모델 초기화
print("\n🔢 Step 2: 임베딩 모델 초기화")
print("-" * 80)

embeddings = OpenAIEmbeddings(
    model="text-embedding-ada-002"
)

print("✅ OpenAI Embeddings 모델 로드 완료")

# Step 3: 벡터 DB 생성
print("\n🗄️ Step 3: 벡터 데이터베이스 생성")
print("-" * 80)

vectorstore = Chroma.from_documents(
    documents=sample_docs,
    embedding=embeddings,
    collection_name="jungle_collection"
)

print("✅ Chroma 벡터 DB 생성 완료")

# Step 4: 유사도 검색 테스트
print("\n🔍 Step 4: 유사도 검색 테스트")
print("-" * 80)

test_queries = [
    "크래프톤 정글은 얼마나 오래 진행되나요?",
    "크래프톤 정글은 어디서 진행되나요?",
    "정글에서 무엇을 배우나요?"
]

for query in test_queries:
    print(f"\n질문: {query}")
    results = vectorstore.similarity_search(query, k=2)

    for i, doc in enumerate(results, 1):
        print(f"  결과 {i}: {doc.page_content}")
        print(f"  메타데이터: {doc.metadata}")


# =============================================================================
# 🤖 SECTION 4: RAG 체인 구성 및 Q&A (15분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 4: RAG 체인으로 Q&A 시스템 구축")
print("=" * 80)

from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# Step 1: 커스텀 프롬프트 템플릿 작성
print("\n📝 Step 1: 프롬프트 템플릿 작성")
print("-" * 80)

template = """당신은 크래프톤 정글에 대한 정보를 제공하는 친절한 안내 봇입니다.
아래 제공된 컨텍스트를 바탕으로 질문에 답변하세요.

컨텍스트:
{context}

질문: {question}

답변 규칙:
1. 컨텍스트에 없는 내용은 "제공된 정보에서 확인할 수 없습니다"라고 답하세요
2. 정확한 숫자와 날짜를 인용하세요
3. 답변은 2-3문장으로 간결하게 작성하세요
4. 친절하고 전문적인 톤을 유지하세요

답변:"""

QA_PROMPT = PromptTemplate(
    template=template,
    input_variables=["context", "question"]
)

print("✅ 프롬프트 템플릿 생성 완료")

# Step 2: RetrievalQA 체인 생성
print("\n🔗 Step 2: RAG 체인 생성")
print("-" * 80)

qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0),
    chain_type="stuff",
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    return_source_documents=True,
    chain_type_kwargs={"prompt": QA_PROMPT}
)

print("✅ RAG 체인 생성 완료")

# Step 3: Q&A 실행 함수
def ask_question(question):
    """질문하고 답변 + 출처 표시"""
    print("\n" + "=" * 80)
    print(f"❓ 질문: {question}")
    print("=" * 80)

    result = qa_chain({"query": question})

    print(f"\n💡 답변:\n{result['result']}")

    print(f"\n📚 참고 문서:")
    for i, doc in enumerate(result['source_documents'], 1):
        print(f"\n  [{i}] {doc.page_content}")
        print(f"      출처: {doc.metadata.get('source', 'unknown')}")

    return result

# Step 4: 다양한 질문 테스트
print("\n🧪 Step 4: 다양한 질문으로 테스트")

test_questions = [
    "크래프톤 정글은 몇 개월 과정인가요?",
    "크래프톤 정글 10기는 언제 시작했나요?",
    "정글에서 어떤 것들을 배울 수 있나요?",
    "크래프톤 정글의 위치는 어디인가요?",
    "크래프톤 정글의 창립자는 누구인가요?"  # 컨텍스트에 없는 정보
]

for question in test_questions:
    ask_question(question)


# =============================================================================
# 📚 SECTION 5: PDF 문서로 RAG 구축 (20분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 5: PDF 문서 처리 및 RAG 구축")
print("=" * 80)

from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Step 1: PDF 파일 업로드 (Colab)
print("\n📤 Step 1: PDF 파일 업로드")
print("-" * 80)
print("아래 코드를 Colab에서 실행하여 PDF를 업로드하세요:\n")
print("""
from google.colab import files
uploaded = files.upload()
pdf_path = list(uploaded.keys())[0]
""")

# 예제를 위한 더미 경로 (실제로는 위 코드로 업로드)
# pdf_path = "sample.pdf"

# Step 2: PDF 로드 및 분석
print("\n📖 Step 2: PDF 로드")
print("-" * 80)

"""
# PDF 로더 실행 (실제 PDF 경로 필요)
loader = PyPDFLoader(pdf_path)
pages = loader.load()

print(f"총 {len(pages)} 페이지 로드됨")
print(f"\\n첫 페이지 미리보기:\\n{pages[0].page_content[:300]}...")
"""

# Step 3: 텍스트 청킹
print("\n✂️ Step 3: 텍스트 분할 (Chunking)")
print("-" * 80)

# 청킹 전략 비교
text_splitters = {
    "작은 청크 (빠른 검색)": RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=30,
        length_function=len
    ),
    "중간 청크 (균형)": RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len
    ),
    "큰 청크 (문맥 유지)": RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        length_function=len
    )
}

# 샘플 텍스트로 청킹 비교
sample_text = """
크래프톤 정글은 게임 개발사 크래프톤이 운영하는 소프트웨어 엔지니어 양성 부트캠프입니다.
6개월 동안 무료로 진행되며, 알고리즘, 시스템 프로그래밍, 웹 개발 등을 학습합니다.
교육생들은 강남구에 위치한 크래프톤 타워에서 학습하며, 24시간 학습 공간과 식사를 제공받습니다.
"""

sample_doc = Document(page_content=sample_text)

for name, splitter in text_splitters.items():
    chunks = splitter.split_documents([sample_doc])
    print(f"\n{name}:")
    print(f"  - 청크 수: {len(chunks)}개")
    print(f"  - 청크 1: {chunks[0].page_content[:100]}...")

# Step 4: 실제 PDF 처리 (주석 해제 후 사용)
"""
# 권장 설정
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    separators=["\\n\\n", "\\n", ". ", " ", ""]
)

chunks = text_splitter.split_documents(pages)
print(f"\\n총 {len(chunks)}개 청크 생성")

# 벡터 DB 생성
pdf_vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="pdf_collection"
)

# RAG 체인 생성
pdf_qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0),
    chain_type="stuff",
    retriever=pdf_vectorstore.as_retriever(search_kwargs={"k": 5}),
    return_source_documents=True
)

# 질문하기
result = pdf_qa_chain({"query": "이 문서의 주요 내용은 무엇인가요?"})
print(f"답변: {result['result']}")
"""


# =============================================================================
# 🆓 SECTION 6: 무료 임베딩 모델 사용 (10분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 6: 무료 임베딩 모델로 비용 절감")
print("=" * 80)

from langchain.embeddings import HuggingFaceEmbeddings

# Step 1: 한국어 임베딩 모델 로드
print("\n🤗 Step 1: HuggingFace 임베딩 모델 로드")
print("-" * 80)

# 한국어 최적화 모델
free_embeddings = HuggingFaceEmbeddings(
    model_name="jhgan/ko-sroberta-multitask",
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': True}
)

print("✅ 한국어 임베딩 모델 로드 완료 (무료)")

# Step 2: 무료 모델로 벡터 DB 생성
print("\n🗄️ Step 2: 무료 모델로 벡터 DB 생성")
print("-" * 80)

free_vectorstore = Chroma.from_documents(
    documents=sample_docs,
    embedding=free_embeddings,
    collection_name="free_collection"
)

print("✅ 무료 임베딩으로 벡터 DB 생성 완료")

# Step 3: 성능 비교
print("\n📊 Step 3: OpenAI vs 무료 모델 성능 비교")
print("-" * 80)

test_query = "크래프톤 정글은 얼마나 오래 진행되나요?"

print(f"질문: {test_query}\n")

# OpenAI 결과
print("OpenAI Embeddings 검색 결과:")
openai_results = vectorstore.similarity_search(test_query, k=2)
for i, doc in enumerate(openai_results, 1):
    print(f"  {i}. {doc.page_content[:60]}...")

# 무료 모델 결과
print("\nHuggingFace Embeddings 검색 결과:")
free_results = free_vectorstore.similarity_search(test_query, k=2)
for i, doc in enumerate(free_results, 1):
    print(f"  {i}. {doc.page_content[:60]}...")


# =============================================================================
# 🎯 SECTION 7: 고급 기능 - 하이브리드 검색 (15분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 7: 고급 검색 기법")
print("=" * 80)

from langchain.retrievers import BM25Retriever, EnsembleRetriever

# Step 1: BM25 (키워드 기반) 검색
print("\n🔍 Step 1: BM25 키워드 검색")
print("-" * 80)

bm25_retriever = BM25Retriever.from_documents(sample_docs)
bm25_retriever.k = 2

bm25_results = bm25_retriever.get_relevant_documents("6개월")
print("BM25 검색 결과 ('6개월' 키워드):")
for i, doc in enumerate(bm25_results, 1):
    print(f"  {i}. {doc.page_content[:60]}...")

# Step 2: 벡터 검색
print("\n🔢 Step 2: 벡터 유사도 검색")
print("-" * 80)

vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
vector_results = vector_retriever.get_relevant_documents("6개월")

print("벡터 검색 결과:")
for i, doc in enumerate(vector_results, 1):
    print(f"  {i}. {doc.page_content[:60]}...")

# Step 3: 하이브리드 검색 (앙상블)
print("\n🎭 Step 3: 하이브리드 검색 (BM25 + Vector)")
print("-" * 80)

ensemble_retriever = EnsembleRetriever(
    retrievers=[bm25_retriever, vector_retriever],
    weights=[0.5, 0.5]  # 동일 가중치
)

hybrid_results = ensemble_retriever.get_relevant_documents("6개월")

print("하이브리드 검색 결과:")
for i, doc in enumerate(hybrid_results, 1):
    print(f"  {i}. {doc.page_content[:60]}...")


# =============================================================================
# 📊 SECTION 8: 평가 및 모니터링 (10분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 8: RAG 시스템 평가")
print("=" * 80)

import time

# Step 1: 검색 품질 평가
print("\n✅ Step 1: 검색 품질 평가")
print("-" * 80)

def evaluate_retrieval(vectorstore, test_cases):
    """검색 품질 평가"""
    results = []

    for case in test_cases:
        docs = vectorstore.similarity_search(case["query"], k=3)

        # 기대 키워드가 검색 결과에 있는지 확인
        relevant = any(case["expected"].lower() in doc.page_content.lower()
                      for doc in docs)

        results.append({
            "query": case["query"],
            "expected": case["expected"],
            "found": relevant
        })

        print(f"질문: {case['query']}")
        print(f"  기대 키워드: {case['expected']}")
        print(f"  검색 성공: {'✅' if relevant else '❌'}")

    accuracy = sum(1 for r in results if r["found"]) / len(results)
    print(f"\n전체 검색 정확도: {accuracy * 100:.1f}%")

    return results

# 테스트 케이스
test_cases = [
    {"query": "크래프톤 정글은 얼마나 진행되나요?", "expected": "6개월"},
    {"query": "정글 10기는 언제 시작했나요?", "expected": "2024"},
    {"query": "어디서 교육을 받나요?", "expected": "강남구"},
]

evaluate_retrieval(vectorstore, test_cases)

# Step 2: 응답 시간 측정
print("\n⏱️ Step 2: 응답 시간 측정")
print("-" * 80)

def measure_response_time(chain, query):
    """응답 시간 측정"""
    start_time = time.time()
    result = chain({"query": query})
    end_time = time.time()

    elapsed = end_time - start_time
    print(f"질문: {query}")
    print(f"응답 시간: {elapsed:.2f}초")
    print(f"답변 길이: {len(result['result'])} 글자\n")

    return elapsed

queries = [
    "크래프톤 정글은 무엇인가요?",
    "커리큘럼을 알려주세요",
]

for query in queries:
    measure_response_time(qa_chain, query)


# =============================================================================
# 🎨 SECTION 9: 응답 시각화 (5분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 9: 검색 결과 시각화")
print("=" * 80)

import pandas as pd

def visualize_search_results(vectorstore, query, k=5):
    """검색 결과를 DataFrame으로 시각화"""
    results = vectorstore.similarity_search_with_score(query, k=k)

    data = []
    for doc, score in results:
        data.append({
            "유사도": f"{(1 - score) * 100:.1f}%",
            "내용": doc.page_content[:80] + "...",
            "주제": doc.metadata.get("topic", "N/A")
        })

    df = pd.DataFrame(data)
    return df

# 시각화 예시
query = "크래프톤 정글의 혜택은?"
df = visualize_search_results(vectorstore, query)

print(f"\n질문: {query}\n")
print(df.to_string(index=False))


# =============================================================================
# 🎯 SECTION 10: 실전 프로젝트 - 대화형 챗봇 (10분)
# =============================================================================

print("\n" + "=" * 80)
print("SECTION 10: 대화형 RAG 챗봇")
print("=" * 80)

from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

# Step 1: 대화 기록 관리
print("\n💬 Step 1: 대화 메모리 설정")
print("-" * 80)

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True,
    output_key="answer"
)

print("✅ 대화 메모리 생성 완료")

# Step 2: 대화형 체인 생성
print("\n🔗 Step 2: 대화형 RAG 체인 생성")
print("-" * 80)

conversational_chain = ConversationalRetrievalChain.from_llm(
    llm=ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0.7),
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    memory=memory,
    return_source_documents=True
)

print("✅ 대화형 체인 생성 완료")

# Step 3: 대화 시뮬레이션
print("\n🗣️ Step 3: 대화 시뮬레이션")
print("-" * 80)

def chat(question):
    """대화형 질문"""
    result = conversational_chain({"question": question})

    print(f"\n사용자: {question}")
    print(f"챗봇: {result['answer']}")

    return result

# 연속 대화 예시
chat("크래프톤 정글은 무엇인가요?")
chat("얼마나 오래 진행되나요?")  # 이전 대화 맥락 활용
chat("그곳에서 무엇을 배울 수 있나요?")


# =============================================================================
# 📝 최종 정리 및 다음 단계
# =============================================================================

print("\n" + "=" * 80)
print("🎉 실습 완료!")
print("=" * 80)

print("""
✅ 완료한 내용:
1. LangChain 환경 설정
2. 기본 LLM 호출
3. 텍스트 임베딩 및 벡터 DB 생성
4. RAG 체인 구성
5. PDF 문서 처리 (준비)
6. 무료 임베딩 모델 사용
7. 하이브리드 검색
8. 시스템 평가
9. 결과 시각화
10. 대화형 챗봇

🚀 다음 단계:
1. 실제 PDF 문서로 RAG 시스템 구축
2. Streamlit으로 UI 개발
3. 다양한 문서 소스 연동 (CSV, 웹 크롤링)
4. LangFlow 같은 No-Code 인터페이스 개발
5. 프로덕션 배포 (FastAPI + Docker)

📚 추가 학습 자료:
- LangChain 공식 문서: https://python.langchain.com/
- LangChain Cookbook: https://github.com/langchain-ai/langchain/tree/master/cookbook
- RAG 논문: https://arxiv.org/abs/2005.11401
""")

print("\n" + "=" * 80)
print("Happy Coding! 🎈")
print("=" * 80)