"""
PowerPoint presentation generation tools with structured content definitions.
"""

from io import BytesIO
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger("GenFilesMCP")


def build_powerpoint_document(
    buffer: BytesIO,
    title: Optional[str] = None,
    slides: Optional[List[Dict[str, Any]]] = None
) -> None:
    """
    Build a PowerPoint presentation programmatically using structured content definitions.
    
    Args:
        buffer: BytesIO buffer to save the presentation to
        title: Presentation title
        slides: List of slide definitions (see examples below)
        
    Slide format examples:
    [
        {
            "title": "Slide Title",
            "subtitle": "Slide Subtitle",
            "layout": "title_slide"
        },
        {
            "title": "Content Slide",
            "content": [
                {"type": "bullet", "text": "Bullet point 1"},
                {"type": "bullet", "text": "Bullet point 2"}
            ],
            "layout": "title_and_content"
        }
    ]
    """
    logger.info(f"Starting PowerPoint presentation generation with {len(slides) if slides else 0} slides")
    try:
        prs = Presentation()
        logger.debug("Presentation object created")
        
        # Set presentation dimensions if needed
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(7.5)
        logger.debug("Presentation dimensions set")
        
        # Add slides
        if slides:
            logger.info(f"Adding {len(slides)} slides to presentation")
            for idx, slide_def in enumerate(slides):
                logger.debug(f"Processing slide {idx + 1}: {slide_def.get('layout', 'unknown')}")
                _add_slide(prs, slide_def)
        else:
            logger.debug("No slides provided")
        
        # Save to buffer
        logger.debug("Saving PowerPoint presentation to buffer")
        prs.save(buffer)
        buffer.seek(0)
        logger.info("PowerPoint presentation generated successfully")
        
    except Exception as e:
        logger.error(f"Failed to generate PowerPoint presentation: {str(e)}", exc_info=True)
        raise Exception(f"Failed to generate PowerPoint presentation: {str(e)}")


def _add_slide(prs: Presentation, slide_def: Dict[str, Any]) -> None:
    """Add a slide to the presentation."""
    layout_name = slide_def.get("layout", "title_and_content")
    logger.debug(f"Adding slide with layout: {layout_name}")
    
    # Get layout
    if layout_name == "title_slide":
        layout = prs.slide_layouts[0]  # Title slide layout
    elif layout_name == "title_and_content":
        layout = prs.slide_layouts[1]  # Title and content layout
    elif layout_name == "blank":
        layout = prs.slide_layouts[6]  # Blank layout
    else:
        layout = prs.slide_layouts[1]  # Default to title and content
    
    slide = prs.slides.add_slide(layout)
    
    # Add title
    if slide_def.get("title"):
        title_shape = slide.shapes.title
        if title_shape:
            title_shape.text = slide_def["title"]
            # Format title
            if slide_def.get("title_format"):
                _format_text_frame(title_shape.text_frame, slide_def["title_format"])
    
    # Add subtitle
    if slide_def.get("subtitle") and layout_name == "title_slide":
        subtitle_shape = slide.placeholders[1]
        if subtitle_shape:
            subtitle_shape.text = slide_def["subtitle"]
    
    # Add content
    if slide_def.get("content"):
        _add_content_to_slide(slide, slide_def["content"])


def _add_content_to_slide(slide, content_items: List[Dict[str, Any]]) -> None:
    """Add content items to a slide."""
    # Get the content placeholder
    body_shape = None
    for shape in slide.placeholders:
        if shape.placeholder_format.idx > 1:  # Skip title and subtitle
            body_shape = shape
            break
    
    if not body_shape:
        return
    
    text_frame = body_shape.text_frame
    text_frame.clear()  # Clear default content
    
    for item in content_items:
        item_type = item.get("type", "").lower()
        
        if item_type == "bullet":
            p = text_frame.add_paragraph()
            p.text = item.get("text", "")
            p.level = item.get("level", 0)
        elif item_type == "text":
            p = text_frame.add_paragraph()
            p.text = item.get("text", "")
            p.level = item.get("level", 0)


def _format_text_frame(text_frame, format_dict: Dict[str, Any]) -> None:
    """Apply formatting to a text frame."""
    for paragraph in text_frame.paragraphs:
        for run in paragraph.runs:
            if format_dict.get("bold"):
                run.font.bold = True
            if format_dict.get("italic"):
                run.font.italic = True
            if format_dict.get("size"):
                run.font.size = Pt(format_dict["size"])
            if format_dict.get("color"):
                hex_color = format_dict["color"].lstrip('#')
                rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
                run.font.color.rgb = RGBColor(*rgb)
