from typing import List, Dict, Any, Union
from smartdoc_ai.app.schemas import (
    DocumentSpec, StyleSpec, StyleItem, 
    ParagraphBlock, HeadingBlock, ListItemBlock, TableBlock, FormulaBlock
)

class FormatterAgent:
    """
    Formatter Agent: 负责将生成的内容块与样式配置组装成最终的 DocumentSpec。
    """
    
    def __init__(self):
        pass

    def format_document(self, blocks: List[Any], topic: str, style_config: Dict[str, Any] = None) -> DocumentSpec:
        """
        组装 DocumentSpec。
        """
        # 1. 默认或传入样式
        style_spec = StyleSpec()
        if style_config:
            if "title" in style_config: style_spec.title = StyleItem(**style_config["title"])
            if "heading" in style_config: style_spec.heading = StyleItem(**style_config["heading"])
            if "body" in style_config: style_spec.body = StyleItem(**style_config["body"])
        
        # 2. 构建元数据
        metadata = {
            "title": topic,
            "author": "SmartDoc-AI 2.0"
        }
        
        # 3. 提取大纲
        outline = [b.content for b in blocks if isinstance(b, HeadingBlock)]
        
        # 4. 创建 DocumentSpec
        spec = DocumentSpec(
            metadata=metadata,
            style_spec=style_spec,
            outline=outline,
            blocks=blocks
        )
        
        return spec
