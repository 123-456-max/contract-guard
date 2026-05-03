from typing import List

def generate_markdown_report(risks: List[dict], conflicts: List[dict], raw_text: str) -> str:
    report = "# 合同风险审查报告\n\n"
    report += "## 审查概况\n"
    report += f"- 检测到 {len(conflicts)} 处潜在冲突\n"
    report += f"- 识别 {len(risks)} 项具体风险\n\n"
    
    report += "## 冲突详情\n"
    for i, c in enumerate(conflicts, 1):
        report += f"### 冲突 {i}：{c.get('clause_pair', '')}\n"
        report += f"- **推理过程**：{c.get('reasoning', '')}\n"
        report += f"- **严重程度**：{c.get('severity', '未知')}\n"
        report += f"- **修改建议**：{c.get('suggested_fix', '')}\n\n"
    
    report += "## 风险清单 (按严重度降序)\n"
    for r in sorted(risks, key=lambda x: x.get('score', 0), reverse=True):
        report += f"- **{r.get('risk_type', '未知风险')}** (评分: {r.get('score', 0)})\n"
        report += f"  - 关联条款: {r.get('clause_id', '')}\n"
        report += f"  - 证据引用: {r.get('evidence', '无')}\n"
        report += f"  - 建议: {r.get('suggestion', '')}\n\n"
    
    return report