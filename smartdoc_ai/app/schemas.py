from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union

class StyleItem(BaseModel):
    font: str = "宋体"
    size: float = 12.0
    color: str = "#000000"
    bold: bool = False
    align: str = "left"
    line_spacing: float = 1.5
    space_before: float = 0.0
    space_after: float = 6.0
    first_line_indent: float = 0.0

class StyleSpec(BaseModel):
    title: StyleItem = Field(default_factory=lambda: StyleItem(font="黑体", size=22, align="center", bold=True))
    heading: StyleItem = Field(default_factory=lambda: StyleItem(font="黑体", size=14, bold=True, space_before=12, space_after=6))
    body: StyleItem = Field(default_factory=lambda: StyleItem(font="宋体", size=12, line_spacing=1.5, first_line_indent=24))

class BaseBlock(BaseModel):
    type: str
    content: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ParagraphBlock(BaseBlock):
    type: str = "paragraph"

class HeadingBlock(BaseBlock):
    type: str = "heading"
    level: int = 1

class ListItemBlock(BaseBlock):
    type: str = "list_item"

class TableBlock(BaseBlock):
    type: str = "table"
    rows: List[List[str]]

class FormulaBlock(BaseBlock):
    type: str = "formula"
    latex: str

class ImageBlock(BaseBlock):
    type: str = "image"
    url: Optional[str] = None
    local_path: Optional[str] = None
    caption: Optional[str] = None

class DocumentSpec(BaseModel):
    metadata: Dict[str, Any] = Field(default_factory=lambda: {"title": "Untitled", "author": "SmartDoc-AI"})
    style_spec: StyleSpec = Field(default_factory=StyleSpec)
    outline: List[str] = Field(default_factory=list)
    blocks: List[Union[ParagraphBlock, HeadingBlock, ListItemBlock, TableBlock, FormulaBlock, ImageBlock]] = Field(default_factory=list)
    citations: List[Dict[str, Any]] = Field(default_factory=list)
    images: List[Dict[str, Any]] = Field(default_factory=list)
    source_refs: List[Dict[str, Any]] = Field(default_factory=list)
