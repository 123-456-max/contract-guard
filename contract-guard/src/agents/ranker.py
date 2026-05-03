from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import json
import os
from typing import List, Dict

api_key = os.getenv("OPENAI_API_KEY")
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, openai_api_key=api_key)

def rank_risks(clauses: List[dict], conflicts: List[dict], retrieved: Dict[int, list]) -> tuple:
    """
    返回 (risks列表, 是否需要回退增加检索)
    """
    # 基于条款和冲突生成风险列表
    clauses_json = json.dumps(clauses, ensure_ascii=False)
    conflicts_json = json.dumps(conflicts, ensure_ascii=False)
    
    prompt = f"""你是一名资深合同风险管理专家。请根据以下结构化合同条款和已检测出的冲突，
识别所有实质风险，并以 JSON 数组返回。数组元素包含：
- clause_id: 对应条款id
- risk_type: 风险类型
- score: 1-10的严重分数
- evidence: 引用的法律依据或逻辑来源
- suggestion: 应对建议
- evidence_count: 证据引用条数

合同条款：
{clauses_json}

已检测冲突：
{conflicts_json}

请确保高风险项(score>=8)至少引用2条证据。只返回JSON数组。"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    content = response.content.strip()
    if "```" in content:
        content = content.split("```")[1].replace("json", "").strip()
    try:
        risks = json.loads(content)
    except json.JSONDecodeError:
        risks = [{"clause_id": 1, "risk_type": "解析失败", "score": 5, 
                  "evidence": "无法生成", "suggestion": "请人工复查", "evidence_count": 0}]
    
    # 检查是否需要回退：存在score>=8且evidence_count<2的项
    need_retry = any(r.get("score", 0) >= 8 and r.get("evidence_count", 0) < 2 for r in risks)
    return risks, need_retry