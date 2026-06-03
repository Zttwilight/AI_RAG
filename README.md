# RAG 智能问答 MVP

基于知识库的 AI 问答系统最小验证版本：

**用户问题 → bge-large-zh 向量化 → Elasticsearch kNN 召回 → Qwen 生成答案**

## 技术栈

| 组件 | 技术 |
|------|------|
| Embedding | BAAI/bge-large-zh-v1.5 (1024 维) |
| 向量库 | Elasticsearch 8.11 |
| LLM | 阿里云 DashScope Qwen |
| 界面 | Streamlit |

## 快速开始

### 1. 启动 Elasticsearch

```bash
docker compose up -d
```

验证：`curl http://localhost:9200`

### 2. 安装 Python 依赖

**前提：** 已安装 [Python 3.10+](https://www.python.org/downloads/)，安装时勾选 **Add python.exe to PATH**。安装后需**重新打开** PowerShell。


#### 手动执行

```powershell
# 1. 创建虚拟环境（只需一次）
python -m venv .venv

# 2. 激活（PowerShell 必须用 .ps1，不要用 activate）
.\.venv\Scripts\Activate.ps1

# 3. 安装依赖
python -m pip install -r requirements.txt
```

**常见报错：**

| 报错 | 原因 | 处理 |
|------|------|------|
| `pip 无法识别` | 未激活 venv，或未装 Python | 用 `python -m pip`，或先运行 `setup.ps1` |
| `无法加载模块 .venv` | PowerShell 激活命令写错 | 用 `.\.venv\Scripts\Activate.ps1`，不要写 `.venv\Scripts\activate` |
| `python 无法识别` | Python 未安装或未加入 PATH | 重装 Python 并勾选 Add to PATH，重启终端 |

**不激活 venv 也可直接运行（推荐省事）：**

```powershell
.\.venv\Scripts\python.exe scripts\ingest.py
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

### 3. 配置环境变量

```bash
copy .env.example .env
```

编辑 `.env`，填入 `DASHSCOPE_API_KEY`（从 [DashScope 控制台](https://dashscope.console.aliyun.com/) 获取）。

### 4. 建库（离线）

将 `.txt` / `.md` 文档放入 `data/` 目录，然后：

```powershell
.\.venv\Scripts\python.exe scripts\ingest.py
```

**添加或更新知识库（如长征、湘江战役、铸牢中华民族共同体意识等）后，务必重建索引：**

```powershell
.\.venv\Scripts\python.exe scripts\ingest.py --recreate
```

详见 [`data/README.md`](data/README.md)。

### 5. 启动问答界面

```bash
streamlit run streamlit_app.py
```

浏览器访问 `http://localhost:8501`

## 验证清单

| 步骤 | 预期 |
|------|------|
| ES 连接 | 侧边栏显示「已连接」 |
| 建库 | `ingest.py` 输出写入条数 > 0 |
| 文档内问题 | 如「RAG 的核心流程是什么？」能召回相关片段并正确回答 |
| 越界问题 | 如「今天天气如何？」应回复无法从知识库找到 |

## 项目结构

```
├── docker-compose.yml    # 本地 ES
├── data/                 # 知识库文档
├── scripts/ingest.py     # 离线建库
├── rag/
│   ├── embedding.py      # bge 向量化
│   ├── es_client.py      # ES 索引与检索
│   ├── chunker.py        # 文档切块
│   ├── llm.py            # DashScope Qwen
│   └── pipeline.py       # RAG 编排
└── streamlit_app.py      # 问答界面
```

## 后期扩展

- Query 改写 → `pipeline.py` 入口
- Hybrid 检索 → `es_client.py` 增加 BM25
- Rerank → 召回后增加重排模块


## 注
此项目是为了测试RAG知识库的一个小demo，data里面的文档也是AI生成的关于长征的一些文字素材。