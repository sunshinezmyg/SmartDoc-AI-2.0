import json
import re
from typing import List, Dict, Any, Union
from pydantic import BaseModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from smartdoc_ai.app.schemas import (
    DocumentSpec, ParagraphBlock, HeadingBlock, 
    ListItemBlock, TableBlock, FormulaBlock, BaseBlock
)

class WriterAgent:
    """
    Writer Agent: 负责根据大纲生成具体的文档内容块。
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", api_key: str = None, base_url: str = None):
        self.llm = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=0.2
        )

    def generate_blocks(self, outline: List[str], topic: str) -> List[Union[ParagraphBlock, HeadingBlock, ListItemBlock, TableBlock, FormulaBlock]]:
        """
        根据大纲和主题生成结构化内容块。
        """
        system_prompt = """
        你是一个专业的文档撰写专家。请根据给出的主题和大纲，生成详细的文档内容。
        输出格式必须是一个 JSON 数组，其中每个元素包含 "type" 和 "content"（或特定字段）。
        
        支持的 type：
        1. "heading": 包含 "level" (1-3) 和 "content"。
        2. "paragraph": 包含 "content"。
        3. "list_item": 包含 "content"。
        4. "table": 包含 "rows" (二维数组)。
        5. "formula": 包含 "latex"。
        
        要求：
        - 严禁输出 Markdown 代码块标记，只输出纯 JSON 数组。
        - 章节标题必须对应大纲。
        - 内容要详实、专业。
        """
        
        user_input = f"主题：{topic}\n大纲：{', '.join(outline)}"
        
        # 调用 LLM (这里使用 LangChain 接口)
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_input)
        ])
        
        content = response.content.strip()
        
        # 清洗代码块标记
        if content.startswith("```"):
            content = re.sub(r"^```[a-zA-Z]*\n?", "", content)
            content = re.sub(r"\n?```$", "", content)
        
        try:
            data = json.loads(content)
            blocks = []
            for item in data:
                itype = item.get("type")
                if itype == "heading":
                    blocks.append(HeadingBlock(level=item.get("level", 1), content=item.get("content")))
                elif itype == "paragraph":
                    blocks.append(ParagraphBlock(content=item.get("content")))
                elif itype == "list_item":
                    blocks.append(ListItemBlock(content=item.get("content")))
                elif itype == "table":
                    blocks.append(TableBlock(rows=item.get("rows", [])))
                elif itype == "formula":
                    blocks.append(FormulaBlock(latex=item.get("latex", "")))
            return blocks
        except Exception as e:
            print(f"[Writer Agent] Error parsing JSON: {e}")
            # Fallback to a single paragraph error message if needed
            return [ParagraphBlock(content=f"内容生成失败: {e}")]
