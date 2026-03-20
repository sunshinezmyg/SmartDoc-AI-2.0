from typing import Annotated, List, Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from smartdoc_ai.knowledge.retriever import Retriever

class QAState(TypedDict):
    question: str
    context: str
    answer: str
    config: Dict[str, Any]

def retrieve_node(state: QAState):
    """
    从向量库检索相关内容。
    """
    retriever = Retriever()
    context = retriever.get_context_string(state["question"], top_k=3)
    return {"context": context}

def generate_node(state: QAState):
    """
    基于检索内容生成回答。
    """
    config = state.get("config", {})
    llm = ChatOpenAI(
        model=config.get("model_name", "gpt-3.5-turbo"),
        openai_api_key=config.get("api_key"),
        openai_api_base=config.get("base_url"),
        temperature=0.3
    )
    
    system_prompt = "你是一个智能问答助手。请基于提供的上下文回答用户的问题。如果上下文中没有答案，请直接说明。"
    user_prompt = f"上下文:\n{state['context']}\n\n问题:\n{state['question']}"
    
    try:
        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        answer = response.content.strip()
    except Exception as e:
        answer = f"生成回答失败: {e}"
        
    return {"answer": answer}

def create_rag_qa_workflow():
    """
    创建 RAG 问答工作流。
    """
    workflow = StateGraph(QAState)
    
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)
    
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    
    return workflow.compile()
