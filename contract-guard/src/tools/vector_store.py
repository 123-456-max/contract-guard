import json
import os
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# 获取当前文件所在目录，方便拼接路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def init_vector_store(api_key: str) -> Chroma:
    # 加载本地法律知识库
    clauses_path = os.path.join(BASE_DIR, "..", "data", "sample_clauses.json")
    with open(clauses_path, "r", encoding="utf-8") as f:
        clauses = json.load(f)
    
    texts = [item["text"] for item in clauses]
    metadatas = [{"id": item["id"]} for item in clauses]
    
    embeddings = OpenAIEmbeddings(openai_api_key=api_key, model="text-embedding-3-small")
    vectorstore = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas,
        collection_name="legal_knowledge",
        persist_directory=None  # 临时存放内存
    )
    return vectorstore

def retrieve_relevant(vectorstore: Chroma, query: str, k: int = 3) -> list:
    docs = vectorstore.similarity_search(query, k=k)
    return [doc.page_content for doc in docs]