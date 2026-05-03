from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import os
from tools.vector_store import init_vector_store, retrieve_relevant

api_key = os.getenv("OPENAI_API_KEY")
vectorstore = init_vector_store(api_key)

def retrieve_for_clauses(clauses: list) -> dict:
    retrieved = {}
    for clause in clauses:
        query = clause["content"]
        docs = retrieve_relevant(vectorstore, query, k=2)
        retrieved[clause["id"]] = docs
    return retrieved