import json
import re
from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

class PlannerAgent:
    """
    Planner Agent: 负责根据用户主题生成文档大纲。
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", api_key: str = None, base_url: str = None):
        self.llm = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=0.5
        )

    def plan_outline(self, topic: str) -> List[str]:
        """
        生成大纲。
        """
        system_prompt = """
        你是一个专业的文档策划师。请根据用户给出的文档主题，策划一个合理的文档大纲。
        输出格式必须是一个字符串列表，如 ["第一章：背景", "第二章：现状", "第三章：展望"]。
        
        要求：
        - 严禁输出 Markdown 代码块标记，只输出纯 JSON 数组。
        - 结构清晰，逻辑严密。
        """
        
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"主题：{topic}")
        ])
        
        content = response.content.strip()
        if content.startswith("```"):
            content = re.sub(r"^```[a-zA-Z]*\n?", "", content)
            content = re.sub(r"\n?```$", "", content)
            
        try:
            return json.loads(content)
        except Exception as e:
            print(f"[Planner Agent] Error parsing JSON: {e}")
            return [f"关于{topic}的报告"]
