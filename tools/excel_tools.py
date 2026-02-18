"""
Excel workbook generation tools with structured content definitions.
"""

from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger("GenFilesMCP")


def build_excel_document(
    buffer: BytesIO,
    title: Optional[str] = None,
    sheets: Optional[List[Dict[str, Any]]] = None
) -> None:
    """
    Build an Excel workbook programmatically using structured content definitions.
    
    Args:
        buffer: BytesIO buffer to save the workbook to
        title: Workbook title
        sheets: List of sheet definitions (see examples below)
        
    Sheet format examples:
    [
        {
            "name": "Sheet1",
            "data": [
                ["Header 1", "Header 2", "Header 3"],
                ["Data 1", "Data 2", "Data 3"],
                ["Data 4", "Data 5", "Data 6"]
            ],
            "header_format": {"bold": True, "color": "CCCCCC"},
            "column_widths": [15, 20, 15]
        }
    ]
    """
    logger.info(f"Starting Excel document generation with {len(sheets) if sheets else 0} sheets")
    try:
        wb = Workbook()
        logger.debug("Workbook created")
        wb.remove(wb.active)  # Remove default sheet
        
        # Add sheets
        if sheets:
            logger.info(f"Adding {len(sheets)} sheets to workbook")
            for idx, sheet_def in enumerate(sheets):
                logger.debug(f"Processing sheet {idx + 1}: {sheet_def.get('name', 'Unnamed')}")
                _add_sheet(wb, sheet_def)
        else:
            # Create default empty sheet
            logger.debug("No sheets provided, creating default sheet")
            wb.create_sheet("Sheet1")
        
        # Save to buffer
        logger.debug("Saving workbook to buffer")
        wb.save(buffer)
        buffer.seek(0)
        logger.info("Excel document generated successfully")
        
    except Exception as e:
        logger.error(f"Failed to generate Excel document: {str(e)}", exc_info=True)
        raise Exception(f"Failed to generate Excel document: {str(e)}")


def _add_sheet(wb: Workbook, sheet_def: Dict[str, Any]) -> None:
    """Add a sheet to the workbook."""
    sheet_name = sheet_def.get("name", "Sheet1")
    data = sheet_def.get("data", [])
    logger.debug(f"Creating sheet: {sheet_name} with {len(data)} rows")
    
    ws = wb.create_sheet(sheet_name)
    
    # Add data
    for row_idx, row_data in enumerate(data, 1):
        for col_idx, cell_data in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.value = cell_data
            
            # Apply header formatting
            if row_idx == 1 and sheet_def.get("header_format"):
                _format_cell(cell, sheet_def["header_format"])
            # Apply data formatting
            elif sheet_def.get("data_format"):
                _format_cell(cell, sheet_def["data_format"])
    
    # Set column widths
    if sheet_def.get("column_widths"):
        for col_idx, width in enumerate(sheet_def["column_widths"], 1):
            ws.column_dimensions[_get_column_letter(col_idx)].width = width


def _format_cell(cell, format_dict: Dict[str, Any]) -> None:
    """Apply formatting to a cell."""
    # Font formatting
    if format_dict.get("bold") or format_dict.get("italic") or format_dict.get("color") or format_dict.get("size"):
        font = Font(
            bold=format_dict.get("bold", False),
            italic=format_dict.get("italic", False),
            color=format_dict.get("color", "000000"),
            size=format_dict.get("size", 11)
        )
        cell.font = font
    
    # Fill formatting
    if format_dict.get("bg_color"):
        fill = PatternFill(start_color=format_dict["bg_color"], end_color=format_dict["bg_color"], fill_type="solid")
        cell.fill = fill
    
    # Alignment
    if format_dict.get("alignment"):
        cell.alignment = Alignment(horizontal=format_dict["alignment"])


def _get_column_letter(col_num: int) -> str:
    """Convert column number to letter (1=A, 2=B, etc.)."""
    result = ""
    while col_num > 0:
        col_num -= 1
        result = chr(col_num % 26 + ord('A')) + result
        col_num //= 26
    return result
