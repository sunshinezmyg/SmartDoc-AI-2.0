import json
import re
from typing import Any, Dict
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from smartdoc_ai.app.schemas import DocumentSpec, ImageBlock, HeadingBlock, ParagraphBlock, ListItemBlock
from smartdoc_ai.workflows.painter_workflow import create_painter_subgraph
from smartdoc_ai.tools.search_tools import DuckDuckGoImageTool

class IllustratorAgent:
    """
    Illustrator Agent (Editor Role in A2A): 
    Responsible for deciding where images are needed and orchestrating the Painter Sub-Graph.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", api_key: str = None, base_url: str = None, img_config: Dict[str, Any] = None):
        # 主编大脑使用的 LLM
        self.llm = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=0.3
        )
        self.config = {
            "model_name": model_name,
            "api_key": api_key,
            "base_url": base_url
        }
        self.img_config = img_config or {}
        
        # 工具初始化
        self.painter_subgraph = create_painter_subgraph()
        self.image_search_tool = DuckDuckGoImageTool()

    def _needs_illustration(self, section_title: str, current_image_count: int) -> dict:
        """
        Ask LLM if illustration is needed, and if so, what type (search vs generate).
        """
        # 强制限制：全文配图通常不超过 2 张，避免堆砌
        if current_image_count >= 2:
            return {"decision": "skip", "prompt": ""}

        system_prompt = """
        你是一个极其挑剔的排版主编。我们的目标是“文质彬彬”，绝不堆砌冗余图片。
        请阅读当前段落标题，决定是否真的有必要配图。
        规则如下：
        1. 必须展示的真实物体（如特定型号的产品、著名地标、真实历史人物），选择 'search'。
        2. 极其复杂的抽象概念，不看图绝对无法理解（如“量子纠缠态架构”、“多层神经网络流程”），选择 'generate'。
        3. 普通文字段落、引言、背景叙述、致谢、结论，请坚决选择 'skip'。
        
        整篇文档你最多只能批准 2 张图片。
        必须返回纯 JSON 格式：{"decision": "skip" | "generate" | "search", "prompt": "关键词或作画Prompt"}
        """
        user_prompt = f"章节标题: {section_title}\n当前已配图数量: {current_image_count}"
        
        try:
            response = self.llm.invoke([
                SystemMessage(content=system_prompt), 
                HumanMessage(content=user_prompt)
            ])
            text = response.content.strip()
            if "```" in text:
                match = re.search(r'```(?:json)?\n(.*?)\n```', text, re.DOTALL)
                if match: text = match.group(1)
            return json.loads(text)
        except Exception as e:
            print(f"[Illustrator] Decision Error: {e}")
            return {"decision": "skip", "prompt": ""}

    def illustrate_document(self, document: DocumentSpec) -> DocumentSpec:
        """
        遍历文档区块，智能分配配图任务。
        优化：将图片插入在章节的第一个段落之后，而不是章节标题紧随其后。
        """
        new_blocks = []
        img_count = 0
        
        # 状态追踪
        pending_illustration = None # 存储待插入的决策信息
        
        for block in document.blocks:
            new_blocks.append(block)
            
            # 1. 发现新章节：做出绘图决策，但先不插入
            if isinstance(block, HeadingBlock):
                decision_info = self._needs_illustration(block.content, img_count)
                if decision_info.get("decision") != "skip":
                    pending_illustration = {
                        "section_title": block.content,
                        "decision": decision_info["decision"],
                        "prompt": decision_info.get("prompt", block.content)
                    }

            # 2. 发现第一个正文段落：如果存在待处理的绘图任务，则在此插入
            elif isinstance(block, ParagraphBlock) and pending_illustration:
                decision = pending_illustration["decision"]
                prompt_or_query = pending_illustration["prompt"]
                section_title = pending_illustration["section_title"]
                
                # A2A 模式：生成原创图片
                if decision == "generate":
                    self._generate_with_ai(section_title, prompt_or_query, new_blocks, document)
                    img_count += 1
                
                # 工具调用模式：搜索网络真实图片
                elif decision == "search":
                    search_results = self.image_search_tool.search_images(prompt_or_query, num_results=1)
                    if search_results:
                        real_url = search_results[0]
                        img_block = ImageBlock(url=real_url, caption=f"图: {section_title} 相关示意")
                        new_blocks.append(img_block)
                        document.images.append({
                            "url": real_url, "caption": img_block.caption, "section": section_title,
                            "search_query": prompt_or_query, "type": "searched"
                        })
                        img_count += 1
                    else:
                        print(f"⚠️ [图片搜索] 未命中素材，启动 AI 视觉创作进行兜底...")
                        self._generate_with_ai(section_title, prompt_or_query, new_blocks, document)
                        img_count += 1
                
                # 处理完毕，清空待处理任务
                pending_illustration = None
                        
        document.blocks = new_blocks
        return document

    def _generate_with_ai(self, section_title, prompt, new_blocks, document):
        print(f"🎨 [AI 绘图] 触发 AI 视觉创作引擎: '{section_title}'...")
        initial_state = {
            "original_request": prompt,
            "current_prompt": "", "image_url": "", "feedback": "", "attempts": 0, "is_approved": False,
            "config": self.config, "img_config": self.img_config
        }
        final_state = self.painter_subgraph.invoke(initial_state)
        final_image_url = final_state.get("image_url")
        
        if final_image_url:
            print(f"✨ [AI 绘图] 创作完成，图像已注入文档。")
            img_block = ImageBlock(url=final_image_url, caption=f"图: {section_title} 结构示意图")
            new_blocks.append(img_block)
            document.images.append({
                "url": final_image_url, "caption": img_block.caption, "section": section_title,
                "painter_prompt": final_state.get("current_prompt"), "type": "generated"
            })
        else:
            print(f"❌ [AI 绘图] 引擎调度失败。")
