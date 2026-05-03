import streamlit as st
import os
from dotenv import load_dotenv
from graph import build_graph
from tools.report_gen import generate_markdown_report
import tempfile

load_dotenv()

st.set_page_config(page_title="ContractGuard - 多Agent合同审查", layout="wide")
st.title("📄 ContractGuard - 多 Agent 合同风险审查系统")
st.markdown("上传一份中文 PDF 合同，体验 4 个 AI Agent 协同完成条款拆解、知识库检索、冲突检测与风险评估的全过程。")

app = build_graph()

uploaded_file = st.file_uploader("选择合同 PDF", type=["pdf"])

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.getvalue())
        pdf_path = tmp.name

    if st.button("🚀 开始审查"):
        with st.spinner("多 Agent 协同工作中..."):
            # 初始化状态
            initial_state = {
                "pdf_path": pdf_path,
                "raw_text": "",
                "clauses": [],
                "retrieved": {},
                "conflicts": [],
                "risks": [],
                "retry_count": 0,
                "need_retry": False,
                "error": None
            }
            
            # 执行 LangGraph 工作流
            final_state = app.invoke(initial_state)
            
            if final_state.get("error"):
                st.error(f"处理出错：{final_state['error']}")
            else:
                st.success("审查完成！以下是报告详情。")
                
                # 展示中间步骤
                with st.expander("📋 条款拆分结果", expanded=False):
                    st.json(final_state["clauses"])
                
                with st.expander("⚖️ 知识库检索结果", expanded=False):
                    st.json(final_state["retrieved"])
                
                with st.expander("🔍 冲突检测详情", expanded=False):
                    st.json(final_state["conflicts"])
                
                # 生成并显示 Markdown 报告
                report = generate_markdown_report(
                    final_state["risks"], 
                    final_state["conflicts"], 
                    final_state["raw_text"]
                )
                st.markdown("## 📊 最终审查报告")
                st.markdown(report)
                
                # 显示回退信息，体现长链推理
                if final_state["retry_count"] > 1:
                    st.info(f"⭕ 系统检测到高风险证据不足，已自动回退补充检索 {final_state['retry_count']-1} 次，实现深度推理闭环。")
        
        os.unlink(pdf_path)