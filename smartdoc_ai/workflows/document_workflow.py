from typing import Annotated, List, Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
import operator

from smartdoc_ai.app.schemas import DocumentSpec
from smartdoc_ai.agents.planner import PlannerAgent
from smartdoc_ai.agents.researcher import ResearcherAgent
from smartdoc_ai.agents.writer import WriterAgent
from smartdoc_ai.agents.formatter import FormatterAgent
from smartdoc_ai.agents.illustrator import IllustratorAgent
from smartdoc_ai.document_engine.render_engine import DocRenderer
from smartdoc_ai.knowledge.retriever import Retriever

# 1. 定义状态结构
class DocumentState(TypedDict):
    topic: str
    style_config: Dict[str, Any]
    outline: List[str]
    source_pack: Dict[str, Any]
    rag_context: str
    blocks: List[Any]
    document: DocumentSpec
    file_path: str
    config: Dict[str, Any]

# 2. 定义节点逻辑
def planner_node(state: DocumentState):
    print("\n" + "="*50)
    print("🚀 [阶段 1/5] 启动文档规划引擎 (Planner)")
    config = state.get("config", {})
    planner = PlannerAgent(
        model_name=config.get("model_name"),
        api_key=config.get("api_key"),
        base_url=config.get("base_url")
    )
    outline = planner.plan_outline(state["topic"])
    print(f"✅ 规划完成，生成 {len(outline)} 个核心章节大纲。")
    return {"outline": outline}

def rag_node(state: DocumentState):
    print("\n" + "="*50)
    print("📚 [RAG] 启动本地知识库检索增强 (RAG Retriever)")
    retriever = Retriever()
    context = retriever.get_context_string(state["topic"], top_k=5)
    print(f"✅ RAG 检索完成，已注入上下文。")
    return {"rag_context": context}

def researcher_node(state: DocumentState):
    print("\n" + "="*50)
    print("🌐 [阶段 2/5] 启动全球知识库检索 (Researcher)")
    config = state.get("config", {})
    researcher = ResearcherAgent(
        model_name=config.get("model_name"),
        api_key=config.get("api_key"),
        base_url=config.get("base_url")
    )
    source_pack = researcher.research(state["topic"], state["outline"])
    print(f"✅ 检索完成，已为各章节聚合参考载荷。")
    return {"source_pack": source_pack}

def writer_node(state: DocumentState):
    print("\n" + "="*50)
    print("✍️ [阶段 3/5] 启动深度文案撰写 (Writer)")
    config = state.get("config", {})
    writer = WriterAgent(
        model_name=config.get("model_name"),
        api_key=config.get("api_key"),
        base_url=config.get("base_url")
    )
    topic_with_context = state["topic"]
    if state.get("rag_context") and state["rag_context"] != "无相关历史文档内容。":
        topic_with_context = f"{state['topic']}\n\n【知识库参考内容】：\n{state['rag_context']}"
    if state.get("source_pack"):
        context_str = "\n".join([f"【{k}】参考资料: {v['summary']}" for k, v in state["source_pack"].items()])
        topic_with_context = f"{topic_with_context}\n\n参考背景资料：\n{context_str}"
        
    blocks = writer.generate_blocks(state["outline"], topic_with_context)
    print(f"✅ 撰写完成，生成 {len(blocks)} 个内容区块。")
    return {"blocks": blocks}

def formatter_node(state: DocumentState):
    print("\n" + "="*50)
    print("📏 [阶段 4/5] 执行文档结构格式化 (Formatter)")
    formatter = FormatterAgent()
    spec = formatter.format_document(
        blocks=state["blocks"],
        topic=state["topic"],
        style_config=state.get("style_config")
    )
    if state.get("source_pack"):
        spec.source_refs = [{"section": k, "summary": v["summary"]} for k, v in state["source_pack"].items()]
    print("✅ 格式化完成，逻辑树已构建。")
    return {"document": spec}

def illustrator_node(state: DocumentState):
    print("\n" + "="*50)
    print("🎨 [阶段 5/5] 启动智能插图系统 (Illustrator)")
    config = state.get("config", {})
    img_config = {
        "model_name": config.get("img_model_name", "qwen-plus"),
        "api_key": config.get("img_api_key", ""),
        "base_url": config.get("img_base_url", "")
    }
    
    illustrator = IllustratorAgent(
        model_name=config.get("model_name"),
        api_key=config.get("api_key"),
        base_url=config.get("base_url"),
        img_config=img_config
    )
    illustrated_doc = illustrator.illustrate_document(state["document"])
    print("✅ 插图任务处理完毕。")
    return {"document": illustrated_doc}

def renderer_node(state: DocumentState):
    print("\n" + "="*50)
    print("🖨️ [最终阶段] 执行 Word 物理渲染 (Renderer)")
    renderer = DocRenderer()
    doc = renderer.render(state["document"])
    output_path = "SmartDoc_Output.docx"
    doc.save(output_path)
    print(f"🎉 任务全部达成！文档已保存至: {output_path}")
    print("="*50 + "\n")
    return {"file_path": output_path}

# 条件边逻辑
def route_after_planner(state: DocumentState) -> str:
    cfg = state.get("config", {})
    if cfg.get("enable_rag", False):
        return "rag"
    if cfg.get("enable_search", False):
        return "researcher"
    return "writer"

def route_after_rag(state: DocumentState) -> str:
    if state.get("config", {}).get("enable_search", False):
        return "researcher"
    return "writer"

def should_illustrate(state: DocumentState) -> str:
    if state.get("config", {}).get("enable_image_generation", False):
        return "illustrator"
    return "renderer"

# 3. 编排工作流
def create_document_workflow():
    workflow = StateGraph(DocumentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("formatter", formatter_node)
    workflow.add_node("illustrator", illustrator_node)
    workflow.add_node("renderer", renderer_node)

    workflow.set_entry_point("planner")

    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {"rag": "rag", "researcher": "researcher", "writer": "writer"}
    )

    workflow.add_conditional_edges(
        "rag",
        route_after_rag,
        {"researcher": "researcher", "writer": "writer"}
    )

    workflow.add_edge("researcher", "writer")
    workflow.add_edge("writer", "formatter")

    workflow.add_conditional_edges(
        "formatter",
        should_illustrate,
        {"illustrator": "illustrator", "renderer": "renderer"}
    )

    workflow.add_edge("illustrator", "renderer")
    workflow.add_edge("renderer", END)

    return workflow.compile()
