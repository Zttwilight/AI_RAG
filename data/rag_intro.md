# RAG 知识库系统简介

RAG（Retrieval-Augmented Generation，检索增强生成）是一种将外部知识库与大型语言模型结合的技术架构。

## 核心流程

1. **文档入库**：将企业文档切块后，使用 Embedding 模型（如 bge-large-zh）转为向量，存入向量数据库。
2. **问题检索**：用户提问时，将问题同样向量化，在向量库中检索 TopK 最相似的文本片段。
3. **答案生成**：将检索到的片段作为上下文，交给大语言模型（如 Qwen）生成最终答案。

## 本 MVP 技术栈

- **Embedding 模型**：BAAI/bge-large-zh-v1.5，输出 1024 维向量，专为中文检索优化。
- **向量数据库**：Elasticsearch 8.11，使用 dense_vector 字段和 kNN 检索。
- **大语言模型**：阿里云 DashScope 的 Qwen 系列（qwen-turbo / qwen-plus）。
- **前端界面**：Streamlit 聊天页面。

## 切块策略

默认按 500 字符滑动窗口切块，重叠 50 字符，避免语义在边界处断裂。切块过大导致向量语义模糊，过小则上下文碎片化。

## 后期扩展方向

完整版 RAG 流水线还包括：Query 改写、Hybrid 混合检索（向量 + BM25）、Rerank 重排序、以及更精细的 Context 拼接策略。
