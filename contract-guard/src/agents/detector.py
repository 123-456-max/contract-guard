from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import json
import os
from typing import List, Dict

api_key = os.getenv("OPENAI_API_KEY")
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, openai_api_key=api_key)

def detect_conflicts(clauses: List[dict], retrieved: Dict[int, list]) -> List[dict]:
    # 简单策略：将相邻两类条款组成配对进行检测
    conflicts = []
    for i in range(len(clauses) - 1):
        clause_a = clauses[i]
        clause_b = clauses[i+1]
        context_a = retrieved.get(clause_a["id"], [])
        context_b = retrieved.get(clause_b["id"], [])
        combined_context = "\n".join(context_a + context_b)
        
        prompt = f"""作为合同分析师，请判断以下两组条款是否存在时间、义务或逻辑上的冲突。
条款A（{clause_a['type']}）：{clause_a['content']}
条款B（{clause_b['type']}）：{clause_b['content']}
相关法律知识：
{combined_context}

请严格返回JSON对象：
{{
  "has_conflict": true/false,
  "reasoning": "逐步推理过程",
  "severity": "高/中/低",
  "suggested_fix": "修改建议"
}}"""
        
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        if "```" in content:
            content = content.split("```")[1].replace("json", "").strip()
        try:
            result = json.loads(content)
            if result.get("has_conflict"):
                result["clause_pair"] = f"{clause_a['type']} vs {clause_b['type']}"
                conflicts.append(result)
        except json.JSONDecodeError:
            continue
    return conflictsfrom langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import json
import os
from typing import List, Dict

api_key = os.getenv("OPENAI_API_KEY")
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, openai_api_key=api_key)

def detect_conflicts(clauses: List[dict], retrieved: Dict[int, list]) -> List[dict]:
    # 简单策略：将相邻两类条款组成配对进行检测
    conflicts = []
    for i in range(len(clauses) - 1):
        clause_a = clauses[i]
        clause_b = clauses[i+1]
        context_a = retrieved.get(clause_a["id"], [])
        context_b = retrieved.get(clause_b["id"], [])
        combined_context = "\n".join(context_a + context_b)
        
        prompt = f"""作为合同分析师，请判断以下两组条款是否存在时间、义务或逻辑上的冲突。
条款A（{clause_a['type']}）：{clause_a['content']}
条款B（{clause_b['type']}）：{clause_b['content']}
相关法律知识：
{combined_context}

请严格返回JSON对象：
{{
  "has_conflict": true/false,
  "reasoning": "逐步推理过程",
  "severity": "高/中/低",
  "suggested_fix": "修改建议"
}}"""
        
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        if "```" in content:
            content = content.split("```")[1].replace("json", "").strip()
        try:
            result = json.loads(content)
            if result.get("has_conflict"):
                result["clause_pair"] = f"{clause_a['type']} vs {clause_b['type']}"
                conflicts.append(result)
        except json.JSONDecodeError:
            continue
    return conflicts