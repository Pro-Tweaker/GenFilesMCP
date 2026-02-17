"""
Markdown document generation tools with structured content definitions.
"""

from io import BytesIO
from typing import List, Dict, Any, Optional


def build_markdown_document(
    buffer: BytesIO,
    content: Optional[List[Dict[str, Any]]] = None
) -> None:
    """
    Build a Markdown document programmatically using structured content definitions.
    
    Args:
        buffer: BytesIO buffer to save the document to
        content: List of content definitions (see examples below)
        
    Content format examples:
    [
        {"type": "heading", "text": "Title", "level": 1},
        {"type": "paragraph", "text": "Regular paragraph text"},
        {"type": "table", "headers": ["Col1", "Col2"], "rows": [[D1", "D2"], ["D3", "D4"]]},
        {"type": "list", "items": ["Item 1", "Item 2"], "ordered": false},
        {"type": "code", "text": "code snippet", "language": "python"},
        {"type": "quote", "text": "quoted text"},
        {"type": "hr"},
    ]
    """
    try:
        lines = []
        
        # Process content
        if content:
            for item in content:
                lines.extend(_process_markdown_item(item))
        
        # Join all lines and encode
        markdown_text = "\n".join(lines)
        buffer.write(markdown_text.encode('utf-8'))
        buffer.seek(0)
        
    except Exception as e:
        raise Exception(f"Failed to generate Markdown document: {str(e)}")


def _process_markdown_item(item: Dict[str, Any]) -> List[str]:
    """Process individual markdown items and return list of lines."""
    
    lines = []
    item_type = item.get("type", "").lower()
    
    if item_type == "heading":
        level = item.get("level", 1)
        text = item.get("text", "")
        lines.append(f"{'#' * level} {text}")
        lines.append("")
        
    elif item_type == "paragraph":
        text = item.get("text", "")
        lines.append(text)
        lines.append("")
        
    elif item_type == "table":
        headers = item.get("headers", [])
        rows = item.get("rows", [])
        
        if headers:
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("|" + "|".join(["---"] * len(headers)) + "|")
            
            for row in rows:
                lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
            
            lines.append("")
        
    elif item_type == "list":
        items = item.get("items", [])
        ordered = item.get("ordered", False)
        level = item.get("level", 0)
        indent = "  " * level
        
        for idx, list_item in enumerate(items, 1):
            if ordered:
                lines.append(f"{indent}{idx}. {list_item}")
            else:
                lines.append(f"{indent}- {list_item}")
        
        lines.append("")
        
    elif item_type == "code":
        text = item.get("text", "")
        language = item.get("language", "")
        
        lines.append(f"```{language}")
        lines.append(text)
        lines.append("```")
        lines.append("")
        
    elif item_type == "quote":
        text = item.get("text", "")
        for line in text.split("\n"):
            lines.append(f"> {line}")
        lines.append("")
        
    elif item_type == "hr":
        lines.append("---")
        lines.append("")
        
    elif item_type == "image":
        alt_text = item.get("alt", "Image")
        url = item.get("url", "")
        lines.append(f"![{alt_text}]({url})")
        lines.append("")
        
    elif item_type == "link":
        text = item.get("text", "Link")
        url = item.get("url", "")
        lines.append(f"[{text}]({url})")
        lines.append("")
        
    elif item_type == "hr":
        lines.append("---")
        lines.append("")
    
    return lines
