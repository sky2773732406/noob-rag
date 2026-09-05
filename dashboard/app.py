""""RAG知识库问答系统 - Streamlit界面"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st
from src.generator import generate_answer
from src.retriever_faiss import retrieve

st.set_page_config(page_title="政务知识库 RAG 问答系统",page_icon="📚",layout="wide")

st.title("📚 政务知识库 RAG 问答系统")
st.caption("数据源：数维杯 B 题数据集（857 份政府工作报告 · 34,420 个切片）")

#侧边栏：检索参数
with st.sidebar:
    st.header("检索参数")
    top_k = st.slider("检索返回片段数(top-k)",3,10,5)
    st.caption("top-k 越大，参考资料越多，回答更全但可能更杂")

#对话历史（存在st.session_state,页面刷新不丢失）
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg:
            with st.expander("📎 引用来源"):
                for s in msg["sources"]:
                    st.write(f"**{s['source']}** 块#{s['chunk_index']}")

#输入框
if prompt := st.chat_input("请问关于政府工作报告的问题..."):
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("检索中..."):
        chunks = retrieve(prompt,top_k=top_k)
        answer = generate_answer(prompt,chunks)

    with st.chat_message("assistant"):
        st.markdown(answer)
        with st.expander("📎 引用来源"):
            for s in chunks:
                st.write(f"**{s['source']}** 块#{s['chunk_index']}")

    st.session_state.messages.append({"role":"assistant","content":answer,"sources":chunks})














































