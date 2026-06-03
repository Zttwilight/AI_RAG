import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

from rag.config import DASHSCOPE_API_KEY, TOP_K
from rag.es_client import ESClient
from rag.pipeline import RAGPipeline

st.set_page_config(page_title="RAG 智能问答", page_icon="💬", layout="wide")
st.title("RAG 智能问答 MVP")
st.caption("bge-large-zh → Elasticsearch → Qwen (DashScope)")

es = ESClient()

with st.sidebar:
    st.header("系统状态")
    es_ok = es.ping()
    st.write(f"Elasticsearch: {'已连接' if es_ok else '未连接'}")
    doc_count = es.count() if es_ok else 0
    st.write(f"索引文档数: {doc_count}")
    top_k = st.slider("TopK 召回数", min_value=1, max_value=10, value=TOP_K)

    api_ok = bool(DASHSCOPE_API_KEY)
    st.write(f"DashScope API Key: {'已配置' if api_ok else '未配置'}")
    if not api_ok:
        st.error("请在 .env 中设置 DASHSCOPE_API_KEY，保存后点击右上角 ⋮ → Rerun")

    if doc_count == 0:
        st.warning("知识库为空，请先运行:\n`python scripts/ingest.py`")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pipeline" not in st.session_state:
    st.session_state.pipeline = None

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("引用片段"):
                for i, src in enumerate(msg["sources"], 1):
                    score = src.get("score")
                    score_str = f"{score:.4f}" if score is not None else "N/A"
                    st.markdown(f"**[{i}] {src['source']}** (score: {score_str})")
                    text = src.get("text", "")
                    st.text(text[:300] + ("..." if len(text) > 300 else ""))

if prompt := st.chat_input("请输入您的问题"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if not es_ok:
            answer = "Elasticsearch 未连接，请先执行 `docker compose up -d`。"
            st.error(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        elif doc_count == 0:
            answer = "知识库为空，请先运行 `python scripts/ingest.py` 建库。"
            st.warning(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        elif not DASHSCOPE_API_KEY:
            answer = "DashScope API Key 未配置，请编辑 .env 后重启 Streamlit（Ctrl+C 再重新运行）。"
            st.error(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        else:
            with st.spinner("检索并生成中..."):
                try:
                    st.session_state.pipeline = RAGPipeline()
                    result = st.session_state.pipeline.ask(prompt, top_k=top_k)
                    st.markdown(result["answer"])
                    if result["sources"]:
                        with st.expander("引用片段"):
                            for i, src in enumerate(result["sources"], 1):
                                score = src.get("score")
                                score_str = f"{score:.4f}" if score is not None else "N/A"
                                st.markdown(f"**[{i}] {src['source']}** (score: {score_str})")
                                text = src["text"]
                                st.text(text[:300] + ("..." if len(text) > 300 else ""))
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": result["answer"],
                            "sources": result["sources"],
                        }
                    )
                except Exception as e:
                    st.error(f"处理失败: {e}")
