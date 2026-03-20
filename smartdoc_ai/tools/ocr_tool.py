import os
import base64
import io
from openai import OpenAI
import PyPDF2

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """提取 PDF 中的纯文本"""
    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        return f"PDF提取失败: {str(e)}"

def extract_text_with_vision_model(file_bytes: bytes, api_key: str, base_url: str) -> str:
    """
    使用视觉大模型 (例如 Qwen-VL) 进行 OCR 文字提取。
    这里使用 Function Calling / Agent Tool 的思想封装为独立能力。
    """
    try:
        # 将图片转为 Base64
        base64_image = base64.b64encode(file_bytes).decode("utf-8")
        
        # 兼容配置
        client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        
        # 尝试调用 qwen-vl-max (Dashscope 视觉模型)
        response = client.chat.completions.create(
            model="qwen-vl-max",
            messages=[
                {
                    "role": "system",
                    "content": "你是一个高精度的OCR文字提取工具。你的任务是提取图片中的所有文字，并保持原有的段落结构。不要包含任何其他的解释性文字。"
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "请提取这张图片中的所有文字内容："},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"OCR 提取失败，请检查视觉模型配置或图片格式: {str(e)}"

def process_document_upload(uploaded_file, api_key: str, base_url: str) -> str:
    """
    统一的文档/图像处理入口
    """
    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()
    
    if file_name.endswith('.txt'):
        return file_bytes.decode("utf-8")
        
    elif file_name.endswith('.docx'):
        import docx
        doc_obj = docx.Document(io.BytesIO(file_bytes))
        parts = []
        for block in doc_obj.element.body:
            tag = block.tag.split('}')[-1]
            if tag == 'p':
                from docx.oxml.ns import qn
                text = "".join(node.text or "" for node in block.iter() if node.tag == qn('w:t'))
                if text.strip():
                    parts.append(text.strip())
            elif tag == 'tbl':
                # 提取表格：每行拼为一行文本
                for row in block.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr'):
                    cells = row.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')
                    row_text = " | ".join(c.text or "" for c in cells if c.text)
                    if row_text.strip():
                        parts.append(row_text.strip())
        return "\n".join(parts)

    elif file_name.endswith('.pdf'):
        return extract_text_from_pdf(file_bytes)
        
    elif file_name.endswith(('.png', '.jpg', '.jpeg', '.webp')):
        # 图像则调用 OCR Tool (Vision Model)
        return extract_text_with_vision_model(file_bytes, api_key, base_url)
        
    else:
        return "不支持的文件格式。"
