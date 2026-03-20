# SmartDoc 2.0 技术架构设计文档（LangChain版）

## 1. 项目定位

**SmartDoc 2.0** 是基于 LangChain/LangGraph 的智能文档生成与知识增强平台，目标是将文档生成、排版、联网搜索、图片生成与历史文档检索融合到一个完整工作流中。

核心能力：

1. 用户主题输入 → 文档生成
2. 高度可配置排版输出（字体、段落、样式、表格、图片位置）
3. 联网搜索增强内容生成（MCP 接口）
4. 图片生成与插入（A2A 接口）
5. 历史文档检索增强生成（RAG）

------

## 2. 系统总体架构

### 2.1 技术栈

| 层级       | 技术           | 职责                                          |
| ---------- | -------------- | --------------------------------------------- |
| 模型与链   | LangChain      | 模型接入、prompt chain、工具调用、检索        |
| 编排       | LangGraph      | 多步骤任务工作流、状态管理、节点控制          |
| 协议与工具 | MCP            | 外部搜索、图片生成、知识库、向量库接口        |
| 多代理协作 | A2A            | 可选的多 Agent 协作（写作、配图、审校、排版） |
| 排版引擎   | render_engine  | 文档渲染与导出（Word docx）                   |
| 向量数据库 | 任意 vector DB | 存储历史文档 embedding 用于 RAG               |

### 2.2 模块设计

```
smartdoc_ai/
├─ app/
│  ├─ api.py             # 前端接口
│  ├─ ui.py              # 用户输入表单 / 主题 /样式选择
│  └─ schemas.py         # Pydantic 数据模型
├─ core/
│  ├─ config.py
│  ├─ logging.py
│  └─ settings.py
├─ agents/
│  ├─ planner.py         # 任务规划 Node
│  ├─ researcher.py      # 搜索/检索 Node
│  ├─ writer.py          # 内容生成 Node
│  ├─ illustrator.py     # 图片生成 Node
│  └─ formatter.py       # 文档结构化 Node
├─ workflows/
│  ├─ document_workflow.py
│  ├─ rag_qa_workflow.py
│  └─ image_enhanced_workflow.py
├─ tools/
│  ├─ render_tools.py    # render_engine 封装
│  ├─ search_tools.py    # MCP 搜索封装
│  ├─ image_tools.py     # MCP/A2A 图片服务封装
│  ├─ rag_tools.py       # RAG 检索工具
│  └─ template_tools.py  # 模板与样式工具
├─ integrations/
│  ├─ llm/
│  │  ├─ models.py
│  │  └─ prompts.py
│  ├─ mcp/
│  │  ├─ client.py
│  │  └─ servers/
│  ├─ a2a/
│  │  └─ image_agent_client.py
│  └─ vectorstore/
│     ├─ embeddings.py
│     └─ store.py
├─ document_engine/
│  ├─ parser.py
│  ├─ render_engine.py
│  ├─ style_manager.py
│  ├─ template_extractor.py
│  └─ exporters.py
├─ knowledge/
│  ├─ ingest.py
│  ├─ chunking.py
│  ├─ retriever.py
│  └─ citation.py
└─ tests/
```

------

## 3. 核心数据结构

### 3.1 DocumentSpec

```
class DocumentSpec(BaseModel):
    metadata: dict       # 文档信息，如标题、创建时间、主题
    style_spec: dict     # 字体、段落、页边距等
    outline: list        # 章节标题
    blocks: list         # 内容块，包括 ParagraphBlock, TableBlock, ImageBlock
    citations: list      # 引用或来源
    images: list         # 图片信息
    source_refs: list    # 搜索/历史文档引用
```

### 3.2 Block 类型

- ParagraphBlock
- HeadingBlock
- TableBlock
- ImageBlock
- QuoteBlock
- CitationBlock

------

## 4. 工作流设计（LangGraph 节点）

### 4.1 Planner Node

- 输入：用户主题、文档类型、排版设置
- 输出：执行计划（需要哪些工具、章节规划、任务步骤）

### 4.2 Researcher Node

- 输入：联网搜索需求
- 功能：
  - MCP 调用 Google 搜索
  - 网页内容抓取
  - 摘要整理与可信度打分
- 输出：SourcePack（可信资料集合）

### 4.3 Writer Node

- 输入：大纲、SourcePack
- 功能：
  - 章节生成
  - 文风控制
  - 图文注释
- 输出：结构化 DocumentSpec

### 4.4 Illustrator Node

- 输入：DocumentSpec
- 功能：
  - 判断哪些章节需要图
  - 调用 A2A / MCP 图片服务
- 输出：带图片的 DocumentSpec

### 4.5 Formatter Node

- 将 DocumentSpec 转化为 render_engine 可识别结构
- 输出：最终 docx 渲染结构

### 4.6 Renderer Node

- 调用 render_engine 输出 docx 文件
- 支持多模板样式、封面、页眉页脚

### 4.7 RAG Node（可选）

- 输入：用户查询
- 功能：
  - 检索历史文档
  - 返回 top-k context
  - LLM 基于 context 回答
- 输出：QA 或辅助生成文档

------

## 5. 技术实施建议

### 5.1 LangChain 使用场景

- 模型接入（OpenAI, Azure, 自训练模型）
- Tool calling（render_engine, 搜索, 图片生成, RAG）
- Retriever + embedding
- Prompt chain + structured output

### 5.2 LangGraph 使用场景

- 多节点工作流编排
- 长链路任务管理
- 支持中断、重试、状态持久化
- 节点间传递 DocumentSpec 对象

### 5.3 MCP / A2A

- MCP 用于工具统一接入
- A2A 可选，用于多 Agent 协作生成图片或审校

------

## 6. MVP 开发顺序

1. **排版重构**
   - 封装 render_engine
   - 定义 DocumentSpec
2. **内容生成**
   - 用户主题 → Planner → Writer → Formatter → Renderer
3. **联网增强**
   - MCP 接入搜索工具
   - 输出 SourcePack
4. **图片生成**
   - Illustrator 节点
   - 图片插入 docx
5. **RAG**
   - 文档向量化、存库
   - 检索问答与辅助生成
6. **A2A 多代理**
   - 多 Agent 协作（可选）

------

## 7. 设计优势

- 保留初代排版核心
- LangChain/LangGraph 组合实现智能工作流
- MCP/A2A 插件化扩展能力
- 支持历史文档知识增强
- 模块化、可扩展、可维护

![ChatGPT Image 2026年3月19日 17_59_04](C:\Users\Administrator\Downloads\ChatGPT Image 2026年3月19日 17_59_04.png)