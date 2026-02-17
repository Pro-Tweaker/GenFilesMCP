"""
Document generation tools using Office-Word-MCP-Server patterns.
"""

from .word_tools import build_word_document
from .excel_tools import build_excel_document
from .powerpoint_tools import build_powerpoint_document
from .markdown_tools import build_markdown_document

__all__ = [
    "build_word_document",
    "build_excel_document", 
    "build_powerpoint_document",
    "build_markdown_document"
]
