from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from smartdoc_ai.tools.search_tools import SearchTool

class ResearcherAgent:
    """
    Researcher Agent: 根据大纲和主题，进行联网搜索，收集参考资料 (SourcePack)。
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", api_key: str = None, base_url: str = None):
        self.llm = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=0.3
        )
        self.search_tool = SearchTool()

    def research(self, topic: str, outline: List[str]) -> Dict[str, Any]:
        """
        针对每个大纲章节，生成优化的关键词查询并收集资料。
        """
        source_pack = {}
        
        for section in outline:
            # 优化：不再直接搜索长标题，而是提炼关键词
            kw_prompt = f"请为主题『{topic}』下的章节『{section}』提炼3个最适合联网搜索的关键词。只输出关键词，用空格分隔。"
            try:
                kw_res = self.llm.invoke([HumanMessage(content=kw_prompt)])
                query = kw_res.content.strip()
            except:
                query = f"{topic} {section}" # Fallback
            
            results = self.search_tool.search(query=query)
            
            # 使用 LLM 总结搜索结果
            context_text = "\n".join([f"- {r['title']}: {r['snippet']}" for r in results])
            
            system_prompt = "你是一个专业的研究助理。请根据提供的搜索结果摘要，提取出对撰写文档最有用的关键信息。保持简洁。"
            user_prompt = f"章节主题: {section}\n搜索结果:\n{context_text}"
            
            try:
                response = self.llm.invoke([
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt)
                ])
                summary = response.content.strip()
            except Exception as e:
                print(f"[Researcher Agent] Error summarising context: {e}")
                summary = context_text
                
            source_pack[section] = {
                "raw_results": results,
                "summary": summary
            }
            
        return source_pack
