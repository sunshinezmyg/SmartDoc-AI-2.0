import io
from typing import Dict, Any
from docx import Document
from docx.shared import RGBColor

def read_file_content(file_obj, file_extension: str) -> str:
    """
    读取上传文件的文本内容。
    支持 .txt, .md, .docx
    """
    content = ""
    try:
        if file_extension in ['.docx', 'docx']:
            doc = Document(file_obj)
            # 提取所有段落文本，用换行符连接
            full_text = []
            for para in doc.paragraphs:
                full_text.append(para.text)
            content = "\n".join(full_text)
        else:
            # 默认为文本文件 (.txt, .md)
            # Streamlit 的 UploadedFile 对象类似于 BytesIO
            stringio = io.StringIO(file_obj.getvalue().decode("utf-8"))
            content = stringio.read()
    except Exception as e:
        print(f"Error reading file: {e}")
        return f"读取文件失败: {str(e)}"
    
    return content

def extract_styles_from_template(file_obj) -> Dict[str, Dict[str, Any]]:
    """
    尝试从上传的 Word 文档中提取样式配置。
    这只是一个简单的启发式提取器，主要提取字体、字号、颜色。
    
    策略：
    1. 寻找文档中第一个使用了 "Heading 1" 样式的段落 -> 提取为 'heading' 配置
    2. 寻找文档中第一个使用了 "Title" 样式的段落 -> 提取为 'title' 配置
    3. 寻找文档中第一个 "Normal" 或没有特定样式的段落 -> 提取为 'body' 配置
    """
    extracted_style = {}
    
    try:
        doc = Document(file_obj)
        
        # 辅助函数：从 Run 或 Paragraph 中提取格式
        def get_format(para):
            style_data = {}
            
            # 优先查看段落中第一个 Run 的显式格式
            if para.runs:
                run = para.runs[0]
                if run.font.name:
                    style_data['font'] = run.font.name
                if run.font.size:
                    style_data['size'] = run.font.size.pt
                if run.font.color and run.font.color.rgb:
                    style_data['color'] = str(run.font.color.rgb)
                if run.font.bold is not None:
                    style_data['bold'] = run.font.bold
            
            # 如果 Run 没设，查看 Paragraph 样式 (这里简化处理，只看显式属性)
            # 实际上 docx 的样式继承链很复杂，这里只做最简单的提取
            
            # 提取对齐
            if para.alignment:
                align_map = {0: 'left', 1: 'center', 2: 'right', 3: 'justify'}
                if para.alignment in align_map:
                    style_data['align'] = align_map[para.alignment]
            
            # 提取行距
            if para.paragraph_format.line_spacing:
                style_data['line_spacing'] = para.paragraph_format.line_spacing
                
            return style_data

        # 扫描段落
        for para in doc.paragraphs:
            style_name = para.style.name
            
            if style_name.startswith('Heading 1') and 'heading' not in extracted_style:
                extracted_style['heading'] = get_format(para)
                # 默认给 heading 加上 level 1 的标识，虽然 config 里不用
                
            elif style_name.startswith('Title') and 'title' not in extracted_style:
                extracted_style['title'] = get_format(para)
                
            elif style_name.startswith('Normal') and 'body' not in extracted_style:
                extracted_style['body'] = get_format(para)

        # 如果没找到特定样式，尝试用前几个段落凑数
        if 'body' not in extracted_style and len(doc.paragraphs) > 0:
             extracted_style['body'] = get_format(doc.paragraphs[-1]) # 假设最后一段是正文

    except Exception as e:
        print(f"Style extraction failed: {e}")
    
    return extracted_style
