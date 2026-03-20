# 💠 SmartDoc AI 2.0

**SmartDoc AI 2.0** 是一款基于 Agent 编排的高级学术/技术文档自动生成引擎。它集成了联网搜索 (Research)、多智能体协作 (Orchestration)、知识库检索 (RAG) 以及专业级 Word 渲染技术，旨在为用户提供从“点子”到“标准文档”的一站式生成体验。

---

## ✨ 核心特性

- **多 Agent 编排**: 采用 LangGraph 架构，实现 Planner, Researcher, Writer, Formatter, Illustrator 等多个智能体的高效协同。
- **动态联网研究**: 实时抓取 DuckDuckGo 搜索结果，结合 LLM 提炼关键信息，确保生成内容的实时性与专业性。
- **专业级渲染**: 深度定制 `python-docx` 引擎，支持中文字体（方正、仿宋等）、公式（LaTeX 转 OMML）、表格、高精度插图的完美排版。
- **RAG 增强**: 内置向量数据库 (ChromaDB)，支持上传本地知识库进行精准内容生成。
- **图像生成集成**: 整合 A2A (Agent-to-Agent) 与 ZhipuAI，根据文档内容自动生成高相关性的示意图。
- **Cyberpunk UI**: 极富未来感的 Streamlit 交互界面，提供沉浸式的操作体验。

---

## 🏗 系统架构

```mermaid
graph TD
    User([用户输入]) --> App[Streamlit UI]
    App --> Workflow[LangGraph Workflow]
    
    subgraph Agents [智能体矩阵]
        P[Planner: 大纲规划]
        R[Researcher: 联网搜索]
        W[Writer: 内容创作]
        I[Illustrator: 绘图指导]
        F[Formatter: 格式对齐]
    end
    
    Workflow --> P & R & W & I & F
    
    subgraph Integrations [核心集成]
        Search[DuckDuckGo Search]
        Vector[ChromaDB / RAG]
        LLM[OpenAI / DeepSeek / Ark]
        Render[Docx Engine / MathML]
    end
    
    R -.-> Search
    W -.-> Vector
    F -.-> Render
    I -.-> ImageGen[ZhipuAI / CogView]
```

---

## 🚀 快速开始

### 1. 环境准备

确保您的系统已安装 Python 3.9+。

```bash
# 克隆仓库
git clone https://github.com/your-username/SmartDoc-AI-2.0.git
cd SmartDoc-AI-2.0

# 安装依赖
pip install -r smartdoc_ai/requirements.txt
```

### 2. 配置密钥

复制 `.env.example` 为 `.env` 并填写您的 API 密钥：

```bash
cp .env.example .env
```

### 3. 运行应用

```bash
streamlit run smartdoc_ai/app/main.py
```

---

## 📂 项目结构

- `smartdoc_ai/`: 核心代码库
  - `agents/`: 各领域 Agent 实现 (Planner, Researcher, etc.)
  - `workflows/`: 基于 LangGraph 的业务流定义
  - `document_engine/`: 核心渲染逻辑，负责 Word 文件的生成
  - `knowledge/`: RAG 知识采集与检索组件
  - `tools/`: 搜索、OCR、绘图等辅助工具类
  - `app/`: Streamlit UI 与交互逻辑
- `docs/`: 设计文档与 API 说明
- `config.json`: 应用持久化配置（本地）
- `plan.md`: 开发计划与进度跟踪

---

## 🛠 开发路线 (Roadmap)

- [x] **v2.0-Alpha**: 核心 Agent 编排框架搭建。
- [x] **v2.0-Beta**: 联网搜索与专业渲染引擎集成。
- [ ] **v2.1**: 引入 `tenacity` 搜索重试机制，增强稳定性。
- [ ] **v2.2**: 支持 PDF/Excel 深度多模态解析。
- [ ] **v2.3**: 导出格式支持 LaTeX 与 Markdown 互转。

---

## 📄 开源协议

MIT License.
