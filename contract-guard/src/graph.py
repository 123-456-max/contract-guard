import os
from typing import TypedDict, List, Optional, Dict
from langgraph.graph import StateGraph, END
from agents.splitter import split_clauses
from agents.retriever import retrieve_for_clauses
from agents.detector import detect_conflicts
from agents.ranker import rank_risks
from tools.pdf_parser import extract_text_from_pdf

class ContractState(TypedDict):
    pdf_path: str
    raw_text: str
    clauses: List[dict]
    retrieved: Dict[int, list]
    conflicts: List[dict]
    risks: List[dict]
    retry_count: int
    need_retry: bool
    error: Optional[str]

def parse_pdf_node(state: ContractState) -> ContractState:
    try:
        text = extract_text_from_pdf(state["pdf_path"])
        return {**state, "raw_text": text, "error": None}
    except Exception as e:
        return {**state, "error": str(e)}

def split_clauses_node(state: ContractState) -> ContractState:
    clauses = split_clauses(state["raw_text"])
    return {**state, "clauses": clauses}

def retrieve_node(state: ContractState) -> ContractState:
    retrieved = retrieve_for_clauses(state["clauses"])
    return {**state, "retrieved": retrieved}

def detect_conflicts_node(state: ContractState) -> ContractState:
    conflicts = detect_conflicts(state["clauses"], state["retrieved"])
    return {**state, "conflicts": conflicts}

def rank_risks_node(state: ContractState) -> ContractState:
    risks, need_retry = rank_risks(state["clauses"], state["conflicts"], state["retrieved"])
    new_retry = state.get("retry_count", 0) + 1
    return {**state, "risks": risks, "need_retry": need_retry, "retry_count": new_retry}

def decide_next(state: ContractState) -> str:
    # 最多回退一次，避免无限循环
    if state.get("need_retry") and state.get("retry_count", 0) < 2:
        return "retrieve"
    return "end"

def build_graph():
    workflow = StateGraph(ContractState)
    
    workflow.add_node("parse_pdf", parse_pdf_node)
    workflow.add_node("split", split_clauses_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("detect_conflicts", detect_conflicts_node)
    workflow.add_node("rank_risks", rank_risks_node)
    
    workflow.set_entry_point("parse_pdf")
    workflow.add_edge("parse_pdf", "split")
    workflow.add_edge("split", "retrieve")
    workflow.add_edge("retrieve", "detect_conflicts")
    workflow.add_edge("detect_conflicts", "rank_risks")
    
    workflow.add_conditional_edges(
        "rank_risks",
        decide_next,
        {
            "retrieve": "retrieve",
            "end": END
        }
    )
    
    return workflow.compile()