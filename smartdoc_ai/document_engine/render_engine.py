import re
import os
import io
import base64
import requests
from typing import List, Dict, Any, Optional, Union
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.oxml.ns import qn
from docx.oxml import parse_xml
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.text.paragraph import Paragraph
from docx.text.run import Run
import latex2mathml.converter
from mathml2omml import convert as convert_mathml_to_omml

from smartdoc_ai.app.schemas import DocumentSpec, StyleItem, BaseBlock, TableBlock, FormulaBlock, ImageBlock, HeadingBlock

class DocRenderer:
    """
    SmartDoc 2.0 渲染引擎。
    从 DocumentSpec 对象渲染为 Word 文档。
    """

    def __init__(self):
        self.doc = Document()

    @staticmethod
    def hex_to_rgb(hex_str: str) -> Optional[RGBColor]:
        if not hex_str: return None
        hex_str = hex_str.lstrip('#')
        if len(hex_str) != 6: return None
        try:
            r = int(hex_str[0:2], 16)
            g = int(hex_str[2:4], 16)
            b = int(hex_str[4:6], 16)
            return RGBColor(r, g, b)
        except ValueError: return None

    @staticmethod
    def set_chinese_font(run: Run, font_name: str):
        run.font.name = font_name
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.get_or_add_rFonts()
        rFonts.set(qn('w:eastAsia'), font_name)

    def _render_formula_omml(self, paragraph: Paragraph, latex_content: str):
        """
        增强型 LaTeX 转换逻辑：具备自动 XML 修复与标签清洗能力。
        """
        try:
            # 1. 清洗 LaTeX
            clean_latex = latex_content.strip().replace(r'\n', ' ')
            
            # 2. LaTeX -> MathML
            mathml = latex2mathml.converter.convert(clean_latex)
            
            # 3. MathML -> OMML
            omml_str = convert_mathml_to_omml(mathml)
            if isinstance(omml_str, bytes):
                omml_str = omml_str.decode('utf-8')

            # 4. [修复] 针对 "Opening and ending tag mismatch: groupChrPr" 的专项清洗
            # 某些公式转换器会生成不匹配的 groupChrPr 闭合标签
            omml_str = omml_str.replace('</m:groupChrPr>', '').replace('<m:groupChrPr>', '<m:groupChrPr/>')
            # 移除冗余的 XML 声明
            omml_str = re.sub(r'<\?xml.*?\?>', '', omml_str)

            # 5. 命名空间智能注入
            math_ns = {
                'xmlns:m': "http://schemas.openxmlformats.org/officeDocument/2006/math",
                'xmlns:w': "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
                'xmlns:r': "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
            }
            
            for prefix, uri in math_ns.items():
                if prefix not in omml_str:
                    attr = f'{prefix}="{uri}"'
                    if '<m:oMathPara' in omml_str:
                        omml_str = omml_str.replace('<m:oMathPara', f'<m:oMathPara {attr}', 1)
                    elif '<m:oMath' in omml_str:
                        omml_str = omml_str.replace('<m:oMath', f'<m:oMath {attr}', 1)
            
            # 6. 安全插入 XML
            try:
                omml_element = parse_xml(omml_str)
                paragraph._p.append(omml_element)
            except Exception as xml_err:
                # 二级修复：如果仍有 groupChr 错误，尝试剥离修饰标签
                if "groupChr" in str(xml_err):
                    omml_str = re.sub(r'</?m:groupChr.*?>', '', omml_str)
                    omml_element = parse_xml(omml_str)
                    paragraph._p.append(omml_element)
                else:
                    raise xml_err
            
        except Exception as e:
            print(f"[Formula Optimization Error] {e}")
            # 回退机制：文本形式呈现
            run = paragraph.add_run(f" {latex_content} ")
            run.italic = True
            run.font.bold = True
            run.font.color.rgb = RGBColor(220, 38, 38)

    def _apply_paragraph_style(self, paragraph: Paragraph, style: StyleItem):
        align_map = {
            'left': WD_ALIGN_PARAGRAPH.LEFT,
            'center': WD_ALIGN_PARAGRAPH.CENTER,
            'right': WD_ALIGN_PARAGRAPH.RIGHT,
            'justify': WD_ALIGN_PARAGRAPH.JUSTIFY
        }
        paragraph.alignment = align_map.get(style.align.lower(), WD_ALIGN_PARAGRAPH.LEFT)
        paragraph.paragraph_format.line_spacing = style.line_spacing
        paragraph.paragraph_format.space_before = Pt(style.space_before)
        paragraph.paragraph_format.space_after = Pt(style.space_after)
        paragraph.paragraph_format.first_line_indent = Pt(style.first_line_indent)

    def _apply_run_style(self, run: Run, style: StyleItem):
        self.set_chinese_font(run, style.font)
        run.font.size = Pt(style.size)
        rgb = self.hex_to_rgb(style.color)
        if rgb: run.font.color.rgb = rgb
        run.font.bold = style.bold

    @staticmethod
    def _clean_text(text: str) -> str:
        """
        物理清洗 Markdown 残留符号。
        """
        if not text: return ""
        # 清除 **bold** 和 __italic__
        text = text.replace("**", "").replace("__", "")
        return text

    def render(self, spec: DocumentSpec) -> Document:
        """
        根据 DocumentSpec 渲染文档。
        """
        self.doc = Document()
        
        # 1. 标题渲染
        title_raw = spec.metadata.get("title", "Untitled Document")
        title_text = self._clean_text(title_raw)
        p_title = self.doc.add_heading(level=0)
        self._apply_paragraph_style(p_title, spec.style_spec.title)
        run_title = p_title.add_run(title_text)
        self._apply_run_style(run_title, spec.style_spec.title)

        # 2. 区块渲染
        for block in spec.blocks:
            if isinstance(block, HeadingBlock):
                p = self.doc.add_heading(level=block.level)
                self._apply_paragraph_style(p, spec.style_spec.heading)
                run = p.add_run(self._clean_text(block.content or ""))
                self._apply_run_style(run, spec.style_spec.heading)

            elif isinstance(block, TableBlock):
                if not block.rows: continue
                table = self.doc.add_table(rows=len(block.rows), cols=len(block.rows[0]))
                table.style = 'Table Grid'
                for r_idx, row_data in enumerate(block.rows):
                    for c_idx, cell_text in enumerate(row_data):
                        cell = table.rows[r_idx].cells[c_idx]
                        cell_p = cell.paragraphs[0]
                        cell_run = cell_p.add_run(self._clean_text(str(cell_text)))
                        self._apply_run_style(cell_run, spec.style_spec.body)
                        if r_idx == 0: cell_run.font.bold = True

            elif isinstance(block, FormulaBlock):
                p = self.doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                self._render_formula_omml(p, block.latex)

            elif isinstance(block, ImageBlock):
                img_stream = None
                
                if block.local_path and os.path.exists(block.local_path):
                    img_stream = block.local_path
                elif block.url:
                    if os.path.exists(block.url):
                        img_stream = block.url
                    elif block.url.startswith("http"):
                        try:
                            resp = requests.get(block.url, timeout=10)
                            if resp.status_code == 200:
                                img_stream = io.BytesIO(resp.content)
                        except: pass
                    elif block.url.startswith("data:"):
                        try:
                            b64_str = block.url.split(",")[1]
                            img_stream = io.BytesIO(base64.b64decode(b64_str))
                        except: pass

                if img_stream:
                    try:
                        # 创建一个居中的段落来放置图片
                        p_img = self.doc.add_paragraph()
                        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run_img = p_img.add_run()
                        run_img.add_picture(img_stream, width=Inches(4.5))
                        
                        if block.caption:
                            p_cap = self.doc.add_paragraph()
                            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            run_cap = p_cap.add_run(self._clean_text(block.caption))
                            run_cap.font.size = Pt(10) # 说明文字稍小
                            run_cap.italic = True
                    except Exception as e:
                        print(f"[Render Engine] Image Error: {e}")
                else:
                    self.doc.add_paragraph(f"[图像无法加载: {block.caption}]")

            else:
                p = self.doc.add_paragraph()
                self._apply_paragraph_style(p, spec.style_spec.body)
                run = p.add_run(self._clean_text(block.content or ""))
                self._apply_run_style(run, spec.style_spec.body)

        return self.doc
