# ContractGuard - 多 Agent 合同风险审查系统

## 项目简介
ContractGuard 基于 LangGraph 构建了一个由 4 个 AI Agent 协作的合同审查流水线，自动完成条款拆分、法律知识库检索、冲突检测和风险评估，并能根据证据充分性自动回退补充检索，体现长链推理能力。

## 核心痛点
企业法务面对大量合同，人工审查耗时且易遗漏隐蔽风险。单一模型难以兼顾多维度分析，且缺乏证据闭环。

## 多 Agent 协作与长链推理
- **条款拆解 Agent**：将 PDF 合同转为结构化条款列表
- **知识库检索 Agent**：为每条自动匹配法律法规
- **冲突检测 Agent**：交叉比对条款，多跳推理是否存在矛盾
- **评级 Agent**：综合打分，如高风险证据不足则**回退到检索节点**重新搜索，直到达标或达到上限

工作流图：
![工作流](screenshots/workflow.png) （可自行补充截图）

## 快速开始
1. 克隆仓库
2. 安装依赖：`pip install -r requirements.txt`
3. 配置 `.env` 文件，设置 `OPENAI_API_KEY`
4. 运行：`streamlit run src/main.py`
5. 上传测试合同 PDF，点击审查

## 技术栈
- LangGraph, LangChain, OpenAI GPT-4o-mini
- ChromaDB 向量检索
- PyMuPDF 解析
- Streamlit 可视化

## 示例截图
（请在此处放置 Streamlit 运行截图和录屏）