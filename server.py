# Native libraries
from json import dumps
from os import getenv
from typing import Annotated, Literal, List, Tuple, Dict, Any, Optional
from enum import Enum
from pathlib import Path
from io import BytesIO
import logging
logging.basicConfig(level=logging.INFO, force=True)
logger = logging.getLogger("GenFilesMCP")

# Third-party libraries
from pydantic import Field, BaseModel
from requests import post, get
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession
from docx import Document

# Utilities
from utils.load_md_templates import load_md_templates
from utils.upload_file import upload_file
from utils.download_file import download_file
from utils.knowledge import create_knowledge

# Document generation tools
from tools import build_word_document, build_excel_document, build_powerpoint_document, build_markdown_document

# Parameters
URL = getenv('OWUI_URL',)
PORT = int(getenv('PORT'))
POWERPOINT_TEMPLATE, EXCEL_TEMPLATE, WORD_TEMPLATE,MARKDOWN_TEMPLATE, MCP_INSTRUCTIONS = load_md_templates()
# Enable or disable automatic creation of knowledge collections after upload
# Defaults to true to preserve existing behavior. Set to 'false' to disable.
ENABLE_CREATE_KNOWLEDGE = getenv('ENABLE_CREATE_KNOWLEDGE', 'true').lower() == 'true'

# Pydantic model for review comments
class ReviewComment(BaseModel):
    index: int
    comment: str

# Initialize FastMCP server
mcp = FastMCP(
    name = "GenFilesMCP",
    instructions = MCP_INSTRUCTIONS,   
    port = PORT,
    host = "0.0.0.0"
)

@mcp.tool(
    name = "generate_powerpoint",
    title = "Generate PowerPoint presentation",
    description = "Generate a PowerPoint presentation using structured slide definitions."
)
async def generate_powerpoint(
    slides: Annotated[
        List[Dict[str, Any]],
        Field(description="REQUIRED: List of slide definitions. Example: [{\"title\": \"Title\", \"subtitle\": \"Subtitle\", \"layout\": \"title_slide\"}]")
    ],
    file_name: Annotated[
        str, 
        Field(description="REQUIRED: Name for the generated PowerPoint file without extension.")
    ],
    title: Annotated[
        Optional[str],
        Field(description="Optional presentation title for metadata")
    ] = None,
    user_id: Annotated[
        str,
        Field(description="Optional user ID to associate with knowledge base")
    ] = "",
    ctx: Context[ServerSession, None] = None
) -> dict:
    """
    Generate a PowerPoint presentation using structured slide definitions.
    
    Slide definition examples:
    - {"title": "Title Slide", "subtitle": "Subtitle", "layout": "title_slide"}
    - {"title": "Content", "content": [{"type": "bullet", "text": "Item 1"}], "layout": "title_and_content"}

    Returns:
        dict: Contains 'file_path_download' with a markdown hyperlink for downloading the generated PowerPoint file.
    """
    logger.info(f"Tool invoked: generate_powerpoint - file_name={file_name}, slides_count={len(slides) if slides else 0}, user_id={user_id}")
    try:
        # Create a buffer for the PowerPoint file
        logger.debug("Creating buffer for PowerPoint file")
        buffer = BytesIO()
        buffer.name = f'{file_name}.pptx'
        
        # Build presentation using structured content
        logger.debug(f"Building PowerPoint presentation with {len(slides) if slides else 0} slides")
        build_powerpoint_document(buffer, title=title, slides=slides)

        # Retrieve authorization header from the request context
        try:
            bearer_token = ctx.request_context.request.headers.get("authorization")
            logger.info(f"Received authorization header")
        except:
            logger.error(f"Error retrieving authorization header")
            bearer_token = None

        # Upload the generated PowerPoint file
        logger.debug(f"Starting file upload for PowerPoint: {file_name}.pptx")
        response, request_data = upload_file(
            url=URL, 
            token=bearer_token, 
            file_data=buffer,
            filename=file_name,
            file_type="pptx"
        )

        # If upload is successful, add to knowledge base
        if "file_path_download" in response and ENABLE_CREATE_KNOWLEDGE and user_id:
            logger.info("Upload successful, creating/updating knowledge base")
            create_knowledge_status = create_knowledge(
                url=URL, 
                token=bearer_token,
                file_id=request_data['id'],
                user_id=user_id
            )
            if create_knowledge_status:
                logger.info("Knowledge base updated successfully.")
            else:
                logger.error(f"Error creating or updating knowledge base")
        elif "error" in response:
            logger.error(f"Error uploading the file: {response}")
        else:
            logger.info("Skipping knowledge creation because ENABLE_CREATE_KNOWLEDGE is false or user_id is empty")

        return response 
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error generating PowerPoint presentation: {error_msg}", exc_info=True)
        return dumps(
            {
                "error": {
                    "message": error_msg
                }
            }, 
            indent=4, 
            ensure_ascii=False
        )

@mcp.tool(
    name = "generate_excel",
    title = "Generate Excel workbook",
    description = "Generate an Excel workbook using structured sheet and data definitions."
)
async def generate_excel(
    sheets: Annotated[
        List[Dict[str, Any]],
        Field(description="REQUIRED: List of sheet definitions. Example: [{\"name\": \"Sheet1\", \"data\": [\"Header 1\", \"Header 2\"], [\"Data 1\", \"Data 2\"]]}]")
    ],
    file_name: Annotated[
        str, 
        Field(description="REQUIRED: Name for the generated Excel file without extension.")
    ],
    user_id: Annotated[
        str,
        Field(description="Optional user ID to associate with knowledge base")
    ] = "",
    ctx: Context[ServerSession, None] = None
) -> dict:
    """
    Generate an Excel workbook using structured sheet definitions.
    
    Sheet definition example:
    {
        "name": "Sheet1",
        "data": [
            ["Header 1", "Header 2", "Header 3"],
            ["Data 1", "Data 2", "Data 3"],
            ["Data 4", "Data 5", "Data 6"]
        ],
        "header_format": {"bold": true, "color": "CCCCCC"},
        "column_widths": [15, 20, 15]
    }

    Returns:
        dict: Contains 'file_path_download' with a markdown hyperlink for downloading the generated Excel file.
    """
    logger.info(f"Tool invoked: generate_excel - file_name={file_name}, sheets_count={len(sheets) if sheets else 0}, user_id={user_id}")
    try:
        # Create a buffer for the Excel file
        logger.debug("Creating buffer for Excel file")
        buffer = BytesIO()
        buffer.name = f'{file_name}.xlsx'
        
        # Build workbook using structured content
        logger.debug(f"Building Excel workbook with {len(sheets) if sheets else 0} sheets")
        build_excel_document(buffer, sheets=sheets)

        # Retrieve authorization header from the request context
        try:
            bearer_token = ctx.request_context.request.headers.get("authorization")
            logger.info(f"Received authorization header")
        except:
            logger.error(f"Error retrieving authorization header")
            bearer_token = None

        # Upload the generated Excel file
        logger.debug(f"Starting file upload for Excel: {file_name}.xlsx")
        response, request_data = upload_file(
            url=URL, 
            token=bearer_token, 
            file_data=buffer,
            filename=file_name,
            file_type="xlsx"
        )

        # If upload is successful, add to knowledge base
        if "file_path_download" in response and ENABLE_CREATE_KNOWLEDGE and user_id:
            logger.info("Upload successful, creating/updating knowledge base")
            create_knowledge_status = create_knowledge(
                url=URL, 
                token=bearer_token,
                file_id=request_data['id'],
                user_id=user_id
            )
            if create_knowledge_status:
                logger.info("Knowledge base updated successfully.")
            else:
                logger.error(f"Error creating or updating knowledge base")
        elif "error" in response:
            logger.error(f"Error uploading the file: {response}")
        else:
            logger.info("Skipping knowledge creation because ENABLE_CREATE_KNOWLEDGE is false or user_id is empty")

        return response 
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error generating Excel document: {error_msg}")
        return dumps(
            {
                "error": {
                    "message": error_msg
                }
            }, 
            indent=4, 
            ensure_ascii=False
        )

@mcp.tool(
    name = "generate_word",
    title = "Generate Word document",
    description = "Generate a Word document using structured content definitions with formatting, tables, lists, and more."
)
async def generate_word(
    file_name: Annotated[
        str,
        Field(description="REQUIRED: Name for the generated Word file without extension.")
    ],
    content: Annotated[
        Optional[List[Dict[str, Any]]],
        Field(description="REQUIRED: List of content items. Example: [{\"type\": \"heading\", \"text\": \"Title\", \"level\": 1}, {\"type\": \"paragraph\", \"text\": \"Text here\"}]")
    ] = None,
    title: Annotated[
        Optional[str],
        Field(description="Optional document title for metadata")
    ] = None,
    author: Annotated[
        Optional[str],
        Field(description="Optional document author for metadata")
    ] = None,
    user_id: Annotated[
        str,
        Field(description="Optional user ID to associate with knowledge base")
    ] = "",
    ctx: Context[ServerSession, None] = None
) -> dict:
    """
    Generate a Word document using structured content definitions.
    
    Content item examples:
    - {"type": "heading", "text": "Title", "level": 1, "bold": true, "size": 24, "color": "003366"}
    - {"type": "paragraph", "text": "Regular text", "size": 12, "bold": false}
    - {"type": "table", "rows": 2, "cols": 3, "data": [["H1", "H2", "H3"], ["D1", "D2", "D3"]]}
    - {"type": "list", "items": ["Item 1", "Item 2"], "style": "bullet"}
    - {"type": "page_break"}

    Returns:
        dict: Contains 'file_path_download' with a markdown hyperlink for downloading the generated Word file.
    """
    logger.info(f"Tool invoked: generate_word - file_name={file_name}, content_items={len(content) if content else 0}, user_id={user_id}")
    try:
        # Validate content presence early to provide a clearer error message
        if not content:
            logger.warn("generate_word called without content")
            return dumps(
                {
                    "error": {
                        "message": "Missing required argument: 'content'. Provide a non-empty list of content items."
                    }
                },
                indent=4,
                ensure_ascii=False
            )
        # Create a buffer for the Word file
        logger.debug("Creating buffer for Word file")
        buffer = BytesIO()
        buffer.name = f'{file_name}.docx'
        
        # Build document using structured content
        logger.debug(f"Building Word document with {len(content)} content items")
        build_word_document(buffer, title=title, author=author, content=content)

        # Retrieve authorization header from the request context
        try:
            bearer_token = ctx.request_context.request.headers.get("authorization")
            logger.info(f"Received authorization header")
        except:
            logger.error(f"Error retrieving authorization header")
            bearer_token = None

        # Upload the generated Word file
        logger.debug(f"Starting file upload for Word: {file_name}.docx")
        response, request_data = upload_file(
            url=URL, 
            token=bearer_token, 
            file_data=buffer,
            filename=file_name,
            file_type="docx"
        )

        # If upload is successful, add to knowledge base
        if "file_path_download" in response and ENABLE_CREATE_KNOWLEDGE and user_id:
            logger.info("Upload successful, creating/updating knowledge base")
            # create knowledge base if not exists
            create_knowledge_status = create_knowledge(
                url=URL, 
                token=bearer_token,
                file_id=request_data['id'],
                user_id=user_id
            )
            if create_knowledge_status:
                logger.info("Knowledge base updated successfully.")
            else:
                logger.error(f"Error creating or updating knowledge base")
        elif "error" in response:
            logger.error(f"Error uploading the file: {response}")
        else:
            logger.info("Skipping knowledge creation because ENABLE_CREATE_KNOWLEDGE is false or user_id is empty")

        return response 
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error generating Word document: {error_msg}")
        return dumps(
            {
                "error": {
                    "message": error_msg
                }
            }, 
            indent=4, 
            ensure_ascii=False
        )

@mcp.tool(
    name="generate_markdown",
    title="Generate Markdown document",
    description="Generate a Markdown document using structured content definitions."
)
async def generate_markdown(
    content: Annotated[
        List[Dict[str, Any]],
        Field(description="REQUIRED: List of markdown content items. Example: [{\"type\": \"heading\", \"text\": \"Title\", \"level\": 1}]")
    ],
    file_name: Annotated[
        str,
        Field(description="REQUIRED: Name for the generated Markdown file without extension.")
    ],
    user_id: Annotated[
        str,
        Field(description="Optional user ID to associate with knowledge base")
    ] = "",
    ctx: Context[ServerSession, None] = None
) -> dict:
    """
    Generate a Markdown document using structured content definitions.
    
    Content item types:
    - {"type": "heading", "text": "Title", "level": 1}
    - {"type": "paragraph", "text": "Text"}
    - {"type": "table", "headers": ["H1", "H2"], "rows": [["D1", "D2"]]}
    - {"type": "list", "items": ["Item 1"], "ordered": false}
    - {"type": "code", "text": "code", "language": "python"}
    - {"type": "quote", "text": "quoted text"}
    - {"type": "image", "url": "path.png", "alt": "Description"}
    - {"type": "link", "text": "Link", "url": "http://example.com"}
    - {"type": "hr"}

    Returns:
        dict: Contains 'file_path_download' with a markdown hyperlink for downloading the generated file.
    """
    logger.info(f"Tool invoked: generate_markdown - file_name={file_name}, content_items={len(content) if content else 0}, user_id={user_id}")
    try:
        # Create a buffer for the Markdown file
        logger.debug("Creating buffer for Markdown file")
        buffer = BytesIO()
        buffer.name = f'{file_name}.md'
        
        # Build markdown using structured content
        logger.debug(f"Building Markdown document with {len(content)} content items")
        build_markdown_document(buffer, content=content)

        # Retrieve authorization header from the request context
        try:
            bearer_token = ctx.request_context.request.headers.get("authorization")
            logger.info(f"Received authorization header")
        except:
            logger.error(f"Error retrieving authorization header")
            bearer_token = None

        # Upload the generated Markdown file
        logger.debug(f"Starting file upload for Markdown: {file_name}.md")
        response, request_data = upload_file(
            url=URL, 
            token=bearer_token, 
            file_data=buffer,
            filename=file_name,
            file_type="md"
        )

        # If upload is successful, add to knowledge base
        if "file_path_download" in response and ENABLE_CREATE_KNOWLEDGE and user_id:
            logger.info("Upload successful, creating/updating knowledge base")
            create_knowledge_status = create_knowledge(
                url=URL, 
                token=bearer_token,
                file_id=request_data['id'],
                user_id=user_id
            )
            if create_knowledge_status:
                logger.info("Knowledge base updated successfully.")
            else:
                logger.error(f"Error creating or updating knowledge base")
        elif "error" in response:
            logger.error(f"Error uploading the file: {response}")
        else:
            logger.info("Skipping knowledge creation because ENABLE_CREATE_KNOWLEDGE is false or user_id is empty")

        return response 
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error generating Markdown document: {error_msg}")
        return dumps(
            {
                "error": {
                    "message": error_msg
                }
            }, 
            indent=4, 
            ensure_ascii=False
        )
    
@mcp.tool(
    name="full_context_docx",
    title="Return the structure of a docx document",
    description="""Return the index, style and text of each element in a docx document. This includes paragraphs, headings, tables, images, and other components. The output is a JSON object that provides a detailed representation of the document's structure and content.
    The Agent will use this tool to understand the content and structure of the document before perform corrections (spelling, grammar, style suggestions, idea enhancements). Agent have to identify the index of each element to be able to add comments in the review_docx tool."""
)
async def full_context_docx(
    file_id: Annotated[
        str, 
        Field(description="ID of the existing docx file to analyze (from a previous chat upload).")
    ],
    file_name: Annotated[
        str, 
        Field(description="The name of the original docx file")
    ],
    ctx: Context[ServerSession, None]
) -> dict:
    """
    Return the structure of a docx document including index, style, and text of each element.
    Returns:
        dict: A JSON object with the structure of the document.
    """
    logger.info(f"Tool invoked: full_context_docx - file_id={file_id}, file_name={file_name}")
    # Retrieve authorization header from the request context
    try:
        bearer_token = ctx.request_context.request.headers.get("authorization")
        logger.info(f"Received authorization header")
    except:
        logger.error(f"Error retrieving authorization header")

    try:
        # Download in memory the docx file using the download_file helper
        logger.debug(f"Downloading docx file: {file_id}")
        docx_file = download_file(
            url=URL, 
            token=bearer_token, 
            file_id=file_id
        )

        if isinstance(docx_file, dict) and "error" in docx_file:
            logger.error(f"Error downloading docx file: {docx_file}")
            return dumps(
                docx_file,
                indent=4,
                ensure_ascii=False
            )
        else:
            # Instantiate a Document object from the in-memory file
            logger.debug("Parsing docx document")
            doc = Document(docx_file)
            
            # Structure to return
            text_body = {
                "file_name": file_name,
                "file_id": file_id,
                "body": []
            }

            # list to store different parts of the document
            parts = []

            for idx, parts in enumerate(doc.paragraphs):
                # text of the paragraph
                text = parts.text.strip()

                if not text:
                    # skip empty paragraphs
                    continue  

                # style of the paragraph
                style = parts.style.name  
                text_body["body"].append({
                    "index": idx,
                    "style": style ,  # style.name
                    "text": text  # text
                })

            logger.info(f"Successfully parsed docx document with {len(text_body['body'])} paragraphs")
            return dumps(
                text_body,
                indent=4,
                ensure_ascii=False
            )
    except Exception as e:
        logger.error(f"Error processing docx file: {str(e)}", exc_info=True)
        return dumps(
            {
                "error": {
                    "message": str(e)
                }
            }, 
            indent=4, 
            ensure_ascii=False
        )

@mcp.tool(
    name="review_docx",
    title="Review and comment on docx document",
    description="""Review an existing docx document, perform corrections (spelling, grammar, style suggestions, idea enhancements), and add comments to cells. Returns a markdown hyperlink for downloading the reviewed file."""
)
async def review_docx(
    file_id: Annotated[
        str, 
        Field(description="ID of the existing docx file to review (from a previous chat upload).")
    ],
    file_name: Annotated[
        str, 
        Field(description="The name of the original docx file")
    ],
    review_comments: Annotated[
        List[ReviewComment], 
        Field(description="List of objects where each object has keys: 'index' (int) and 'comment' (str). Example: [{'index': 0, 'comment': 'Fix typo'}].")
    ],
    user_id: Annotated[
        str,
        Field(description="User ID to associate the knowledge base with the correct user.")
    ],
    ctx: Context[ServerSession, None]
) -> dict:
    """
    Review an existing docx document and add comments to specified elements.
    Returns:
        dict: Contains 'file_path_download' with a markdown hyperlink for downloading the reviewed docx file.
              Format: "[Download {filename}.docx](/api/v1/files/{id}/content)"
    """
    logger.info(f"Tool invoked: review_docx - file_id={file_id}, file_name={file_name}, comments_count={len(review_comments) if review_comments else 0}, user_id={user_id}")
    # Retrieve authorization header from the request context
    try:
        bearer_token = ctx.request_context.request.headers.get("authorization")
        logger.info(f"Received authorization header")
    except:
        logger.error(f"Error retrieving authorization header")

    try:
        
        # Download the existing docx file
        logger.debug(f"Downloading docx file for review: {file_id}")
        docx_file = download_file(URL, bearer_token, file_id)
        if isinstance(docx_file, dict) and "error" in docx_file:
            logger.error(f"Error downloading docx file: {docx_file}")
            return dumps(docx_file, indent=4, ensure_ascii=False)

        # Load the document
        logger.debug("Loading docx document")
        doc = Document(docx_file)

        # Add comments to specified paragraphs
        logger.info(f"Adding {len(review_comments)} review comments to document")
        paragraphs = list(doc.paragraphs)  # Get list of paragraphs
        comments_added = 0
        for item in review_comments:
            try:
                index = item.index
                comment_text = item.comment
            except (AttributeError, TypeError):
                # malformed item; skip
                logger.warn(f"Skipping malformed comment item: {item}")
                continue

            if index is None or comment_text is None:
                continue

            if 0 <= index < len(paragraphs):
                para = paragraphs[index]
                if para.runs:  # Ensure there are runs to comment on
                    # Add comment to the first run of the paragraph
                    logger.debug(f"Adding comment to paragraph {index}: {comment_text[:50]}...")
                    doc.add_comment(
                        runs=[para.runs[0]],
                        text=comment_text,
                        author="AI Reviewer",
                        initials="AI"
                    )
                    comments_added += 1
            else:
                logger.warn(f"Comment index {index} out of range for {len(paragraphs)} paragraphs")

        logger.info(f"Added {comments_added} comments to document")

        # Create a buffer for the reviewed file
        logger.debug("Saving reviewed document to buffer")
        buffer = BytesIO()
        buffer.name = f'{Path(file_name).stem}_reviewed.docx'
        doc.save(buffer)
        buffer.seek(0)

        # Upload the reviewed docx file
        logger.debug(f"Uploading reviewed document: {Path(file_name).stem}_reviewed.docx")
        response, request_data = upload_file(
            url=URL, 
            token=bearer_token, 
            file_data=buffer,
            filename=f"{Path(file_name).stem}_reviewed",
            file_type="docx"
        )

        # If upload is successful, add to knowledge base
        if "file_path_download" in response and ENABLE_CREATE_KNOWLEDGE:
            logger.info("Upload successful, creating/updating knowledge base")
            # create knowledge base if not exists
            create_knowledge_status = create_knowledge(
                url=URL, 
                token=bearer_token,
                file_id=request_data['id'],
                user_id=user_id,
                knowledge_name="Documents Reviewed by AI"
            )
            if create_knowledge_status:
                logger.info("Knowledge base updated successfully.")
            else:
                logger.error(f"Error creating or updating knowledge base")
        elif "error" in response:
            logger.error(f"Error uploading the file: {response}")
        else:
            logger.info("Skipping knowledge creation because ENABLE_CREATE_KNOWLEDGE is false")

        return response
    
    except Exception as e:
        logger.error(f"Error reviewing docx file: {str(e)}", exc_info=True)
        return dumps(
            {
                "error": {
                    "message": str(e)
                }
            }, 
            indent=4, 
            ensure_ascii=False
        )
    
# Initialize and run the server
if __name__ == "__main__":
    logger.info("====== Initializing GenFilesMCP Server ======")
    logger.info(f"Server configuration:")
    logger.info(f"  URL: {URL}")
    logger.info(f"  PORT: {PORT}")
    logger.info(f"  ENABLE_CREATE_KNOWLEDGE: {ENABLE_CREATE_KNOWLEDGE}")
    logger.info("Starting MCP server with streamable-http transport")
    mcp.run(
        transport="streamable-http"
    )

