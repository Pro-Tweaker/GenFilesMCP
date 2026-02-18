from pathlib import Path
import logging

logger = logging.getLogger("GenFilesMCP")

def load_md_templates() -> tuple[str, str, str, str]:
    """
    Load Markdown templates for PowerPoint, Excel, Word, and Markdown generation tools.

    Returns:
        
        tuple[str, str, str, str]: A tuple containing the Markdown templates for
                                   PowerPoint, Excel, Word, and Markdown respectively.    
    """
    logger.info("Loading Markdown templates")

    try:
        # Load Markdown template files
        logger.debug("Loading PowerPoint template")
        with open(Path("template","powerpoint.md"), "r", encoding="utf-8") as f:
            POWERPOINT_TEMPLATE = f.read()

        logger.debug("Loading Excel template")
        with open(Path("template","excel.md"), "r", encoding="utf-8") as f:
            EXCEL_TEMPLATE = f.read()

        logger.debug("Loading Word template")
        with open(Path("template","word.md"), "r", encoding="utf-8") as f:
            WORD_TEMPLATE = f.read()

        logger.debug("Loading Markdown template")
        with open(Path("template","markdown.md"), "r", encoding="utf-8") as f:
            MARKDOWN_TEMPLATE = f.read()

        logger.debug("Loading MCP instructions")
        with open(Path("template","mcp_instructions.md"), "r", encoding="utf-8") as f:
            MCP_INSTRUCTIONS = f.read()

        logger.info("All templates loaded successfully")
        return (
            POWERPOINT_TEMPLATE,
            EXCEL_TEMPLATE,
            WORD_TEMPLATE,
            MARKDOWN_TEMPLATE,
            MCP_INSTRUCTIONS
        )
    
    except Exception as e:
        logger.error(f"Error loading Markdown templates: {e}", exc_info=True)
        raise RuntimeError(f"Error loading Markdown templates: {e}")