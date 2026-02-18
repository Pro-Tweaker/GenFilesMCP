"""
Word document generation tools using python-docx with Office-Word-MCP-Server patterns.
"""

from io import BytesIO
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import List, Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger("GenFilesMCP")


def build_word_document(
    buffer: BytesIO,
    title: Optional[str] = None,
    author: Optional[str] = None,
    content: Optional[List[Dict[str, Any]]] = None
) -> None:
    """
    Build a Word document programmatically using structured content definitions.
    
    Args:
        buffer: BytesIO buffer to save the document to
        title: Document title for metadata
        author: Document author for metadata
        content: List of content definitions (see examples below)
        
    Content format examples:
    [
        {"type": "heading", "text": "Title", "level": 1, "bold": True, "size": 24, "color": "003366"},
        {"type": "paragraph", "text": "Paragraph text", "size": 12, "bold": False, "italic": False},
        {"type": "table", "rows": 2, "cols": 3, "data": [["H1", "H2", "H3"], ["D1", "D2", "D3"]]},
        {"type": "list", "items": ["Item 1", "Item 2"], "style": "bullet"},
        {"type": "page_break"},
    ]
    """
    logger.info("Starting Word document generation")
    try:
        doc = Document()
        logger.debug("Document object created")
        
        # Set document metadata
        if title:
            doc.core_properties.title = title
            logger.debug(f"Document title set to: {title}")
        if author:
            doc.core_properties.author = author
            logger.debug(f"Document author set to: {author}")
        
        # Process content
        if content:
            logger.info(f"Processing {len(content)} content items")
            for idx, item in enumerate(content):
                logger.debug(f"Processing item {idx + 1}: type={item.get('type')}")
                _process_content_item(doc, item)
        else:
            logger.debug("No content provided for Word document")
        
        # Save to buffer
        logger.debug("Saving Word document to buffer")
        doc.save(buffer)
        buffer.seek(0)
        logger.info("Word document generated successfully")
        
    except Exception as e:
        logger.error(f"Failed to generate Word document: {str(e)}", exc_info=True)
        raise Exception(f"Failed to generate Word document: {str(e)}")


def _process_content_item(doc: Document, item: Dict[str, Any]) -> None:
    """Process individual content items and add them to the document."""
    
    item_type = item.get("type", "").lower()
    logger.debug(f"Processing content item type: {item_type}")
    
    if item_type == "heading":
        _add_heading(doc, item)
    elif item_type == "paragraph":
        _add_paragraph(doc, item)
    elif item_type == "table":
        _add_table(doc, item)
    elif item_type == "list":
        _add_list(doc, item)
    elif item_type == "page_break":
        doc.add_page_break()
    elif item_type == "image":
        _add_image(doc, item)
    elif item_type == "line":
        _add_line(doc, item)


def _add_heading(doc: Document, item: Dict[str, Any]) -> None:
    """Add a formatted heading to the document."""
    text = item.get("text", "")
    level = item.get("level", 1)
    
    heading = doc.add_heading(text, level=level)
    
    # Apply formatting
    if item.get("alignment"):
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER if item["alignment"].lower() == "center" else WD_ALIGN_PARAGRAPH.LEFT
    
    for run in heading.runs:
        if item.get("bold"):
            run.font.bold = True
        if item.get("italic"):
            run.font.italic = True
        if item.get("size"):
            run.font.size = Pt(item["size"])
        if item.get("color"):
            run.font.color.rgb = RGBColor(*_hex_to_rgb(item["color"]))
        if item.get("font"):
            run.font.name = item["font"]


def _add_paragraph(doc: Document, item: Dict[str, Any]) -> None:
    """Add a formatted paragraph to the document."""
    text = item.get("text", "")
    style = item.get("style")
    
    para = doc.add_paragraph(text, style=style)
    
    # Apply formatting
    if item.get("alignment"):
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if item["alignment"].lower() == "center" else WD_ALIGN_PARAGRAPH.LEFT
    
    for run in para.runs:
        if item.get("bold"):
            run.font.bold = True
        if item.get("italic"):
            run.font.italic = True
        if item.get("size"):
            run.font.size = Pt(item["size"])
        if item.get("color"):
            run.font.color.rgb = RGBColor(*_hex_to_rgb(item["color"]))
        if item.get("font"):
            run.font.name = item["font"]


def _add_table(doc: Document, item: Dict[str, Any]) -> None:
    """Add a formatted table to the document."""
    rows = item.get("rows", 2)
    cols = item.get("cols", 2)
    data = item.get("data", [])
    
    table = doc.add_table(rows=rows, cols=cols)
    table.style = 'Table Grid'
    
    # Fill table data
    for row_idx, row in enumerate(table.rows):
        for col_idx, cell in enumerate(row.cells):
            if row_idx < len(data) and col_idx < len(data[row_idx]):
                cell.text = str(data[row_idx][col_idx])
                
                # Format header row if specified
                if row_idx == 0 and item.get("header_format"):
                    _format_table_cell(cell, item.get("header_format", {}))
                elif row_idx > 0 and item.get("data_format"):
                    _format_table_cell(cell, item.get("data_format", {}))


def _add_list(doc: Document, item: Dict[str, Any]) -> None:
    """Add a bulleted or numbered list to the document."""
    items = item.get("items", [])
    style = item.get("style", "bullet")
    
    style_name = 'List Bullet' if style.lower() == 'bullet' else 'List Number'
    
    for list_item in items:
        doc.add_paragraph(list_item, style=style_name)


def _add_image(doc: Document, item: Dict[str, Any]) -> None:
    """Add an image to the document."""
    image_path = item.get("path")
    width = item.get("width")
    
    if not image_path:
        return
    
    try:
        if width:
            doc.add_picture(image_path, width=Inches(width))
        else:
            doc.add_picture(image_path)
    except Exception as e:
        # If image fails, add a note instead
        doc.add_paragraph(f"[Image: {image_path}]")


def _add_line(doc: Document, item: Dict[str, Any]) -> None:
    """Add a blank line/paragraph."""
    text = item.get("text", "")
    doc.add_paragraph(text)


def _format_table_cell(cell, format_dict: Dict[str, Any]) -> None:
    """Apply formatting to a table cell."""
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            if format_dict.get("bold"):
                run.font.bold = True
            if format_dict.get("italic"):
                run.font.italic = True
            if format_dict.get("size"):
                run.font.size = Pt(format_dict["size"])
            if format_dict.get("color"):
                run.font.color.rgb = RGBColor(*_hex_to_rgb(format_dict["color"]))
            if format_dict.get("text_color"):
                run.font.color.rgb = RGBColor(*_hex_to_rgb(format_dict["text_color"]))
            if format_dict.get("font"):
                run.font.name = format_dict["font"]


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 6:
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return (0, 0, 0)  # Default to black
