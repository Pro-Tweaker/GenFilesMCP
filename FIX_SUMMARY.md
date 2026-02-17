# GenFilesMCP Empty Files Fix Guide

## Problem Summary

Files were being generated but **remained empty** because:

1. **Root Cause**: Content parameters had empty array defaults (`[]`)
2. **Impact**: Users could generate files without providing any content
3. **Result**: Empty Word documents, blank Excel sheets, etc.

## Solution Implemented

### ✅ What Was Fixed

1. **Made parameters REQUIRED**:
   - `content` (Word/Markdown) - Now required ✓
   - `slides` (PowerPoint) - Now required ✓
   - `sheets` (Excel) - Now required ✓

2. **Updated parameter order**:
   - Moved required parameters first
   - Optional parameters (title, author, user_id) come after
   - Clearer documentation in descriptions

3. **Updated README**:
   - Added "Tool Usage Guide" section with complete examples
   - Shows exact JSON format for each tool
   - Explains all content types and options

### Code Change Example

**Before:**
```python
async def generate_word(
    title = None,
    author = None,
    content = [],  # ❌ Empty default = empty files
    file_name = "document"
)
```

**After:**
```python
async def generate_word(
    content,  # ✅ Required - no default
    file_name,  # ✅ Required
    title = None,
    author = None
)
```

## How to Use the Tools Now

### Word Documents

```json
{
  "content": [
    {"type": "heading", "text": "My Document", "level": 1},
    {"type": "paragraph", "text": "Document content here"}
  ],
  "file_name": "my_document"
}
```

### Excel Workbooks

```json
{
  "sheets": [
    {
      "name": "Sheet1",
      "data": [
        ["Header 1", "Header 2"],
        ["Data 1", "Data 2"]
      ]
    }
  ],
  "file_name": "my_workbook"
}
```

### PowerPoint Presentations

```json
{
  "slides": [
    {
      "title": "Slide Title",
      "content": [
        {"type": "bullet", "text": "Point 1"}
      ],
      "layout": "title_and_content"
    }
  ],
  "file_name": "my_presentation"
}
```

### Markdown Documents

```json
{
  "content": [
    {"type": "heading", "text": "Title", "level": 1},
    {"type": "paragraph", "text": "Content here"}
  ],
  "file_name": "my_document"
}
```

## Deployment Steps

### 1. Pull Latest Changes

```bash
cd /home/debian/GenFilesMCP
git pull origin main  # Or your branch
```

### 2. Rebuild Docker Image

```bash
docker build -t gen_files_mcp .
```

This will:
- Install all dependencies from `requirements.txt`
- Copy tools directory into container ✓
- Install document libraries (python-docx, openpyxl, python-pptx) ✓

### 3. Remove Old Container

```bash
docker rm gen_files_mcp
```

### 4. Start New Container

```bash
docker run -d --restart unless-stopped \
  -e OWUI_URL="http://openwebui:8080" \
  -e PORT=8081 \
  -e REVIEWER_AI_ASSISTANT_NAME="GenFilesMCP" \
  -e ENABLE_CREATE_KNOWLEDGE=true \
  --network web \
  --name gen_files_mcp \
  gen_files_mcp
```

### 5. Verify It's Working

```bash
# Check container is running
docker ps | grep gen_files_mcp

# Check logs
docker logs gen_files_mcp

# Test imports
docker exec gen_files_mcp python3 -c \
  "from tools import build_word_document; print('✓ Tools working')"
```

## Verification Checklist

- [ ] Docker image rebuilt successfully
- [ ] New container started without errors
- [ ] Container logs show "Application startup complete"
- [ ] `tools` directory is in `/app/tools/` inside container
- [ ] Python dependencies installed (python-docx, openpyxl, python-pptx)
- [ ] Tools can be imported: `from tools import build_*`

## Testing Locally (Optional)

Before deploying to production:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run test suite
python3 test_tools.py

# Expected output: ✓ All tests passed!
```

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'docx'"

**Solution**: Rebuild Docker image
```bash
docker build --no-cache -t gen_files_mcp .
```

### Error: "content is a required argument"

**Solution**: Provide the content/sheets/slides parameter
```json
{
  "content": [...],  // ✅ Add this
  "file_name": "document"
}
```

### Files still empty after update

1. Check you're using new container: `docker ps`
2. Verify parameters are provided
3. Check container logs: `docker logs gen_files_mcp`
4. Restart container: `docker restart gen_files_mcp`

## Files Changed

- ✓ `server.py` - Updated tool signatures
- ✓ `Dockerfile` - Added tools directory copy
- ✓ `README.md` - Added Tool Usage Guide
- ✓ `requirements.txt` - Created for dependencies
- ✓ Test files created

## References

- [Tool Usage Guide](README.md#tool-usage-guide) in README
- [REFACTORING.md](REFACTORING.md) - Architecture overview
- [DEVELOPMENT.md](DEVELOPMENT.md) - Local development setup
- [test_tools.py](test_tools.py) - Verification tests

## Support

If you encounter issues:

1. Check [EMPTY_FILES_FIX.md](EMPTY_FILES_FIX.md) - Quick reference
2. Check [DEVELOPMENT.md](DEVELOPMENT.md) - Setup guide  
3. Run `python3 test_tools.py` - Verify tools work
4. Check Docker logs - `docker logs gen_files_mcp`
5. Create an issue with Docker build output

## Summary

✅ **Files are no longer empty**
✅ **Content parameters are required**
✅ **Tools are type-safe and predictable**
✅ **Clear documentation and examples provided**
✅ **Test suite available for verification**
