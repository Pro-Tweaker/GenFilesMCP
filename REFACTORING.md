# GenFilesMCP - Refactored with Structured Tools

This project has been refactored to use **structured tools and code** instead of AI-generated Python scripts. It now uses patterns from the [Office-Word-MCP-Server](https://github.com/GongRzhe/Office-Word-MCP-Server) repository.

## Architecture Change

### Before
Users would provide complete Python scripts that were executed with `exec()`:
```python
python_script = "def word(): ..."  # User provides entire script
exec(python_script, context)  # AI generates this
```

### After
Users provide **structured JSON parameters** that are passed to dedicated tool functions:
```python
content = [
    {"type": "heading", "text": "Title", "level": 1},
    {"type": "paragraph", "text": "Content"}
]
build_word_document(buffer, title="Doc", author="User", content=content)
```

## Tools Structure

### Word Documents (`tools/word_tools.py`)
The `build_word_document()` function supports:
- **Headings**: Multiple levels with formatting (bold, italic, color, size, alignment)
- **Paragraphs**: Formatted text with font customization
- **Tables**: Multi-row/column tables with header and data formatting
- **Lists**: Bulleted and numbered lists
- **Images**: Image insertion with width scaling
- **Page Breaks**: Content separation
- **Lines**: Blank lines for spacing

### Excel Workbooks (`tools/excel_tools.py`)
The `build_excel_document()` function supports:
- **Multiple Sheets**: Create workbooks with multiple named sheets
- **Column Widths**: Customize column sizing
- **Header Formatting**: Bold, colors, alignment
- **Data Formatting**: Cell styling and alignment
- **Tables**: Full spreadsheet data management

### PowerPoint Presentations (`tools/powerpoint_tools.py`)
The `build_powerpoint_document()` function supports:
- **Multiple Slides**: Title, content, and blank layouts
- **Bulleted Content**: Hierarchical bullet points with formatting
- **Slide Layouts**: Title slide, content slide, blank slide
- **Text Formatting**: Bold, italic, colors, font sizes

### Markdown Documents (`tools/markdown_tools.py`)
The `build_markdown_document()` function supports:
- **Headings**: Multiple levels (H1-H6)
- **Paragraphs**: Regular text blocks
- **Tables**: Markdown-formatted tables
- **Lists**: Ordered and unordered lists
- **Code Blocks**: Syntax-highlighted code with language specification
- **Blockquotes**: Quoted text
- **Images & Links**: Markdown image and link syntax
- **Horizontal Rules**: Content separators

## MCP Tools

### `generate_word`
```python
await generate_word(
    title: str = None,
    author: str = None,
    content: List[Dict] = [],
    file_name: str = "document",
    user_id: str = ""
)
```

### `generate_excel`
```python
await generate_excel(
    sheets: List[Dict] = [],
    file_name: str = "workbook",
    user_id: str = ""
)
```

### `generate_powerpoint`
```python
await generate_powerpoint(
    title: str = None,
    slides: List[Dict] = [],
    file_name: str = "presentation",
    user_id: str = ""
)
```

### `generate_markdown`
```python
await generate_markdown(
    content: List[Dict] = [],
    file_name: str = "document",
    user_id: str = ""
)
```

## Content Item Examples

### Word Document
```json
{
  "title": "Report",
  "author": "User",
  "content": [
    {"type": "heading", "text": "Executive Summary", "level": 1, "bold": true, "size": 28},
    {"type": "paragraph", "text": "This is the summary."},
    {"type": "table", "rows": 2, "cols": 3, "data": [["Col1", "Col2", "Col3"], ["D1", "D2", "D3"]]},
    {"type": "list", "items": ["Item 1", "Item 2"], "style": "bullet"},
    {"type": "page_break"}
  ]
}
```

### Excel Workbook
```json
{
  "sheets": [
    {
      "name": "Sheet1",
      "data": [
        ["Header 1", "Header 2"],
        ["Data 1", "Data 2"]
      ],
      "header_format": {"bold": true, "bg_color": "CCCCCC"},
      "column_widths": [15, 20]
    }
  ]
}
```

### PowerPoint Presentation
```json
{
  "title": "My Presentation",
  "slides": [
    {"title": "Title Slide", "subtitle": "Subtitle", "layout": "title_slide"},
    {"title": "Content", "content": [{"type": "bullet", "text": "Point 1"}], "layout": "title_and_content"}
  ]
}
```

### Markdown Document
```json
{
  "content": [
    {"type": "heading", "text": "Title", "level": 1},
    {"type": "paragraph", "text": "Introduction"},
    {"type": "table", "headers": ["H1", "H2"], "rows": [["D1", "D2"]]},
    {"type": "list", "items": ["Item 1", "Item 2"], "ordered": false},
    {"type": "code", "text": "print('hello')", "language": "python"}
  ]
}
```

## Color Format

Colors can be specified as hexadecimal strings without the `#` prefix:
- `"003366"` - Dark blue
- `"FFFFFF"` - White
- `"000000"` - Black
- `"FF0000"` - Red

## Benefits

1. **No Code Execution**: No arbitrary Python execution via `exec()`
2. **Type Safety**: Structured parameters with validation
3. **Predictable**: Tools behave consistently
4. **Maintainable**: Clear separation of concerns
5. **Testable**: Each tool function can be unit tested
6. **Based on Proven Patterns**: Uses Office-Word-MCP-Server approach

## Project Structure

```
GenFilesMCP/
├── server.py                 # Main MCP server with tool definitions
├── tools/
│   ├── __init__.py
│   ├── word_tools.py         # Word document generation
│   ├── excel_tools.py        # Excel workbook generation
│   ├── powerpoint_tools.py   # PowerPoint presentation generation
│   └── markdown_tools.py     # Markdown document generation
├── template/
│   ├── word.md              # Word tool documentation
│   ├── excel.md             # Excel tool documentation
│   ├── powerpoint.md        # PowerPoint tool documentation
│   └── markdown.md          # Markdown tool documentation
└── utils/
    ├── upload_file.py
    ├── download_file.py
    └── knowledge.py
```

## Migration Guide

If you had existing workflows using the old template-based approach, you can migrate by:

1. **Identify the document content** you want to create
2. **Translate to structured format**
3. **Use the appropriate tool** with JSON parameters

For example, if you had a script that created a Word document with a heading and paragraph:
```python
# Old approach
doc.add_heading("Title", level=1)
doc.add_paragraph("Text here")
```

Becomes:
```json
// New approach
{
  "content": [
    {"type": "heading", "text": "Title", "level": 1},
    {"type": "paragraph", "text": "Text here"}
  ]
}
```
