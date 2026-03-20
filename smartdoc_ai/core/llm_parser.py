import json
import re
import time
from typing import List, Dict, Any
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # 允许在未安装 openai 库时运行 mock 模式

# 最大字符数限制，超过此长度将分块处理
MAX_CHUNK_LENGTH = 12000 

def parse_text_with_llm(raw_text: str, api_key: str = None, base_url: str = None, model: str = "gpt-3.5-turbo") -> List[Dict[str, Any]]:
    """
    利用 LLM 将原始文本解析为结构化 JSON 数据。
    支持长文本自动分块处理，并清洗 Markdown 格式残留。
    
    :param raw_text: 用户输入的原始文本。
    :param api_key: OpenAI 兼容 API Key。如果为空，则进入 Mock 模式。
    :param base_url: OpenAI 兼容 Base URL (如 DeepSeek, Moonshot 地址)。
    :param model: 模型名称。
    :return: 结构化的 JSON 列表。
    """

    # -----------------------
    # 1. Mock Mode (测试模式)
    # -----------------------
    if not api_key:
        print("[LLM Parser] 警告: 未提供 API Key，运行在 Mock 模式。返回预设测试数据。")
        return [
            {"type": "title", "content": "智能文档生成演示 (Mock Data)"},
            {"type": "paragraph", "content": "这是一个在没有 API Key 时自动返回的测试段落。它模拟了 LLM 解析后的结构化数据。"},
            {"type": "heading", "level": 1, "content": "第一章：项目背景"},
            {"type": "paragraph", "content": "本项目旨在利用 LLM 强大的自然语言理解能力，将混乱的草稿文本转化为排版精美的 Word 文档。"},
            {"type": "heading", "level": 2, "content": "1.1 核心技术"},
            {"type": "list_item", "content": "OpenAI 接口兼容 (DeepSeek/Moonshot)"},
            {"type": "list_item", "content": "Python-docx 自动化排版"},
            {"type": "list_item", "content": "OXML 底层字体控制"}
        ]

    # 检查依赖
    if OpenAI is None:
        raise ImportError("请先安装 openai 库: pip install openai")

    # -----------------------
    # 2. Chunking Logic
    # -----------------------
    chunks = _split_text_smartly(raw_text, MAX_CHUNK_LENGTH)
    if len(chunks) > 1:
        print(f"[LLM Parser] 文本过长 ({len(raw_text)} chars)，已自动切分为 {len(chunks)} 个片段进行并行处理。")

    all_parsed_data = []
    
    # -----------------------
    # 3. Processing Loop
    # -----------------------
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    for i, chunk in enumerate(chunks):
        print(f"[LLM Parser] Processing chunk {i+1}/{len(chunks)}...")
        chunk_result = _call_llm_single_chunk(client, chunk, model)
        if chunk_result:
            all_parsed_data.extend(chunk_result)
        else:
            print(f"[LLM Parser] Warning: Chunk {i+1} failed to parse or returned empty.")

    # -----------------------
    # 4. Global Post-Processing
    # -----------------------
    # 1. 处理 Markdown 表格
    all_parsed_data = _post_process_markdown_tables(all_parsed_data)
    # 2. 清洗 Markdown 格式符号 (如 **)
    all_parsed_data = _clean_content_artifacts(all_parsed_data)
    
    return all_parsed_data

def _split_text_smartly(text: str, max_length: int) -> List[str]:
    """
    智能分块：优先在双换行符处分割，其次在单换行符，最后强制分割。
    """
    if len(text) <= max_length:
        return [text]
    
    chunks = []
    while len(text) > max_length:
        # 尝试在 max_length 之前的最后一个双换行符处分割
        split_idx = text.rfind('\n\n', 0, max_length)
        if split_idx == -1:
            # 尝试单换行符
            split_idx = text.rfind('\n', 0, max_length)
        if split_idx == -1:
            # 尝试句号
            split_idx = text.rfind('。', 0, max_length)
        if split_idx == -1:
            # 实在找不到，强制分割
            split_idx = max_length
        
        chunks.append(text[:split_idx].strip())
        text = text[split_idx:].strip()
    
    if text:
        chunks.append(text)
    
    return chunks

def _call_llm_single_chunk(client, text_chunk: str, model: str) -> List[Dict[str, Any]]:
    """
    处理单个文本块的 LLM 调用，包含重试机制和固定 Seed
    """
    system_prompt = """
    你是一个专业的文档结构化分析助手。你的任务是将用户输入的非结构化文本解析为严格的 JSON 数组结构。

    【核心原则】
    1. **严禁修改原文**：输出 JSON 中的 "content" 字段应尽可能保留原文信息，但**必须去除 Markdown 格式符号**（如 **加粗**、__斜体__ 等），只保留纯文本内容。
    2. **严格顺序**：输出的 JSON 数组元素必须严格按照原文的段落/表格/公式出现顺序排列。
    3. **完整性**：必须包含原文的所有信息，不要遗漏。
    4. **JSON 格式安全**：所有字符串必须符合 JSON 标准（转义引号和反斜杠）。

    请识别以下内容元素，并映射为对应的 type：
    1. "title": 文档的主标题。
    2. "heading": 章节标题。必须包含 "level" 字段 (整数 1-3)。
    3. "paragraph": 普通正文段落。
    4. "list_item": 列表项。
    5. "table": 表格数据。必须包含 "rows" 字段 (List of List of Strings)。
    6. "formula": 数学公式 (LaTeX 格式)。

    输出格式要求：
    - 必须且只能输出一个 JSON 数组。
    - 示例对象：{"type": "paragraph", "content": "纯文本内容..."}
    
    防御性指令：
    - 不要输出 Markdown 代码块标记。
    - 若无法解析返回 []。
    """

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text_chunk}
                ],
                temperature=0.1,
                max_tokens=4000,
                seed=42 # 固定 Seed 以提高稳定性
            )
            result_content = response.choices[0].message.content.strip()
            
            # 清洗代码块标记
            if result_content.startswith("```"):
                result_content = re.sub(r"^```[a-zA-Z]*\n?", "", result_content)
                result_content = re.sub(r"\n?```$", "", result_content)
            result_content = result_content.strip()

            data = json.loads(result_content)
            if isinstance(data, list):
                return data
            else:
                print(f"[LLM Parser] Chunk attempt {attempt+1} failed: Not a list.")

        except json.JSONDecodeError:
            # 尝试自动修复转义字符
            try:
                fixed_content = re.sub(r'\\(?![/u"\\bfnrt])', r'\\\\', result_content)
                data = json.loads(fixed_content)
                if isinstance(data, list): return data
            except:
                pass
            print(f"[LLM Parser] Chunk attempt {attempt+1} JSON decode failed.")
        except Exception as e:
            print(f"[LLM Parser] Chunk attempt {attempt+1} API Error: {e}")
        
        # 指数退避重试
        if attempt < max_retries - 1:
            time.sleep(1 * (attempt + 1))
            
    print(f"[LLM Parser] Chunk failed after {max_retries} attempts.")
    return []

def _clean_content_artifacts(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    清洗内容中的 Markdown 残留符号 (如 **, __)
    """
    for item in data:
        content = item.get('content')
        if content and isinstance(content, str):
            # 去除 **bold**
            content = content.replace("**", "")
            # 去除 __italic__
            content = content.replace("__", "")
            # 去除 `code` (可选，视需求而定，这里暂且保留或只去反引号)
            # content = content.replace("`", "") 
            
            item['content'] = content
            
        # 针对 Table 的单元格也要清洗
        if item.get('type') == 'table' and 'rows' in item:
            new_rows = []
            for row in item['rows']:
                new_row = [
                    cell.replace("**", "").replace("__", "") if isinstance(cell, str) else cell 
                    for cell in row
                ]
                new_rows.append(new_row)
            item['rows'] = new_rows
            
    return data

def _post_process_markdown_tables(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    后处理：检查是否有被误识别为 paragraph 的 Markdown 表格，并进行转换。
    """
    for i, item in enumerate(data):
        if item.get('type') == 'paragraph':
            content = item.get('content', '').strip()
            lines = [l.strip() for l in content.split('\n') if l.strip()]
            
            # 判断是否像 Markdown 表格: 至少2行，且包含 |
            if len(lines) >= 2 and all('|' in line for line in lines):
                try:
                    rows = []
                    valid_table = True
                    for line in lines:
                        cleaned_line = line.strip()
                        if cleaned_line.startswith('|'): cleaned_line = cleaned_line[1:]
                        if cleaned_line.endswith('|'): cleaned_line = cleaned_line[:-1]
                        
                        # 忽略分隔行 (---)
                        if re.match(r'^[\\s\-\:|]+$', line):
                            continue
                            
                        cells = [c.strip().replace("**", "") for c in cleaned_line.split('|')]
                        rows.append(cells)
                    
                    if len(rows) >= 1:
                        data[i] = {
                            "type": "table", 
                            "rows": rows
                        }
                except:
                    pass
    return data

def generate_summary(raw_text: str, api_key: str = None, base_url: str = None, model: str = "gpt-3.5-turbo") -> str:
    """
    生成文本的简要总结。
    """
    if not api_key:
        return "【演示总结】本文主要讨论了 SmartDoc-AI 的核心功能，包括渲染引擎、LLM 解析及前端交互的实现细节。（这是 Mock 模式下的自动回复）"
    
    if OpenAI is None:
        return "Error: OpenAI library not installed."

    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 截断以防过长
    trunc_text = raw_text[:3000]
    prompt = f"请用精炼的语言（100字以内）总结以下文本的主要内容，提取关键信息：\n\n{trunc_text}"

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=300
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"总结生成失败: {str(e)}"


if __name__ == "__main__":
    # 简单的本地测试
    print("Testing Mock Mode:")
    mock_data = parse_text_with_llm("test content")
    print(json.dumps(mock_data, ensure_ascii=False, indent=2))