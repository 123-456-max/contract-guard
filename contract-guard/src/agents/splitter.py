from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import json
import os
from typing import List

api_key = os.getenv("OPENAI_API_KEY")
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, openai_api_key=api_key)

def split_clauses(text: str) -> List[dict]:
    # 简单截断避免超长
    text_snippet = text[:12000]
    prompt = f"""你是资深法务助理。请将以下合同文本拆分为独立的条款单元。
严格以 JSON 数组返回，每个元素包含：
- id: 序号(从1开始)
- type: 条款类型，如付款/交付/违约责任/保密/知识产权/争议解决/其他
- content: 该条款的原文片段
合同片段：
{text_snippet}
只返回JSON数组，不要多余内容。"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    content = response.content.strip()
    # 清理可能的markdown包裹
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
    try:
        clauses = json.loads(content)
        return clauses
    except json.JSONDecodeError:
        # 解析失败降级：返回整段作为一个条款
        return [{"id": 1, "type": "全文", "content": text_snippet}]