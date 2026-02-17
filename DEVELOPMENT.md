# Local Development Setup

This guide helps you set up the GenFilesMCP project for local development and testing.

## Prerequisites

- Python 3.13 or higher
- pip or pipx
- (Optional) Docker for containerized testing

## Option 1: Virtual Environment Setup (Recommended)

### Step 1: Create a Virtual Environment

```bash
cd /home/debian/GenFilesMCP
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run Tests

```bash
# Test imports
python3 -c "from tools import build_word_document, build_excel_document, build_powerpoint_document, build_markdown_document; print('✓ All tools imported successfully')"

# Run the server
python3 server.py
```

## Option 2: Using UV (Fast Python Package Manager)

UV is already used in the Docker setup. To use it locally:

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync dependencies
uv sync

# Run server
uv run server.py
```

## Option 3: Docker Setup

### Build the Image

```bash
docker build -t gen_files_mcp .
```

### Run the Container

```bash
docker run -it \
  -e OWUI_URL="http://openwebui:8080" \
  -e PORT=8081 \
  -e REVIEWER_AI_ASSISTANT_NAME="GenFilesMCP" \
  -e ENABLE_CREATE_KNOWLEDGE=true \
  --network web \
  gen_files_mcp
```

## Verifying the Installation

### Test Word Document Generation

```python
from io import BytesIO
from tools import build_word_document

buffer = BytesIO()
content = [
    {"type": "heading", "text": "Test Document", "level": 1},
    {"type": "paragraph", "text": "This is a test paragraph."}
]
build_word_document(buffer, title="Test", author="Developer", content=content)
print("✓ Word document created successfully")
```

### Test Excel Workbook Generation

```python
from io import BytesIO
from tools import build_excel_document

buffer = BytesIO()
sheets = [
    {
        "name": "Sheet1",
        "data": [["Header 1", "Header 2"], ["Data 1", "Data 2"]]
    }
]
build_excel_document(buffer, sheets=sheets)
print("✓ Excel workbook created successfully")
```

### Test PowerPoint Generation

```python
from io import BytesIO
from tools import build_powerpoint_document

buffer = BytesIO()
slides = [
    {"title": "Title Slide", "subtitle": "Subtitle", "layout": "title_slide"}
]
build_powerpoint_document(buffer, slides=slides)
print("✓ PowerPoint presentation created successfully")
```

### Test Markdown Generation

```python
from io import BytesIO
from tools import build_markdown_document

buffer = BytesIO()
content = [
    {"type": "heading", "text": "Test Markdown", "level": 1},
    {"type": "paragraph", "text": "This is a test paragraph."}
]
build_markdown_document(buffer, content=content)
print("✓ Markdown document created successfully")
```

## Troubleshooting

### ModuleNotFoundError: No module named 'docx'

**Solution**: Make sure you've installed the dependencies:
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install python-docx openpyxl python-pptx
```

### Python Version Mismatch

The project requires Python 3.13 or higher. Check your version:
```bash
python3 --version
```

### Environment Setup Issues

If you're using Debian/Ubuntu and encounter externally-managed-environment errors:

1. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Or use `--break-system-packages` (not recommended):
   ```bash
   pip install --break-system-packages -r requirements.txt
   ```

## Development Workflow

1. **Make Changes**: Edit files in the `tools/` directory
2. **Test Locally**: Use the verification scripts above
3. **Run Tests**: Execute any unit tests if available
4. **Rebuild Docker**: `docker build -t gen_files_mcp .`
5. **Deploy**: `docker run ...` with the new image

## File Structure for Development

```
GenFilesMCP/
├── server.py              # Main MCP server
├── tools/                 # Document generation tools
│   ├── __init__.py
│   ├── word_tools.py      # Word document logic
│   ├── excel_tools.py     # Excel workbook logic
│   ├── powerpoint_tools.py # PowerPoint logic
│   └── markdown_tools.py  # Markdown logic
├── utils/                 # Utility functions
├── template/              # MCP tool documentation
├── requirements.txt       # Python dependencies
├── pyproject.toml         # Project configuration
└── Dockerfile             # Docker configuration
```

## Key Dependencies

- **python-docx**: Word document generation
- **openpyxl**: Excel workbook creation
- **python-pptx**: PowerPoint presentation generation
- **mcp**: Model Context Protocol framework
- **pydantic**: Data validation
- **requests**: HTTP client for file uploads

All dependencies are listed in `requirements.txt` and `pyproject.toml`.
