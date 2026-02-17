# Action Plan: Deploy Empty Files Fix

## Quick Summary

**Problem:** Files were generated but empty (no content)  
**Cause:** Content parameters had empty defaults  
**Fix:** Made content required + updated documentation  
**Time to Fix:** ~5 minutes

---

## Step 1: Rebuild Docker Image (2 min)

```bash
cd /home/debian/GenFilesMCP
docker build -t gen_files_mcp .
```

**What this does:**
- Installs python-docx, openpyxl, python-pptx
- Copies tools directory into container
- Downloads all dependencies

**Expected output:**
```
...
#16 [stage-0 11/12] COPY server.py .
#17 [stage-0 12/12] RUN uv sync --frozen
Building [==========================] 100%
Successfully built gen_files_mcp
```

---

## Step 2: Stop Old Container (1 min)

```bash
docker rm gen_files_mcp
```

If container doesn't exist, that's fine.

---

## Step 3: Start New Container (1 min)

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

---

## Step 4: Verify It Works (1 min)

```bash
# Wait for startup
sleep 5

# Check it's running
docker logs gen_files_mcp | tail -10

# Expected: "Application startup complete"
```

---

## Step 5: Test with Content (Optional)

```bash
# Test Word generation
python3 << 'EOF'
import requests
import json

# Example: Generate a Word document WITH content
response = requests.post(
    "http://localhost:8081/api/generate_word",
    json={
        "content": [
            {"type": "heading", "text": "Test Document", "level": 1},
            {"type": "paragraph", "text": "This document has content!"}
        ],
        "file_name": "test_document"
    }
)
print(response.json())
EOF
```

---

## How to Use the Tools Now

### ❌ Don't Do This (Will Fail - No Content)
```python
{
  "file_name": "report"
}
```

### ✅ Do This (Provides Content)
```python
{
  "content": [
    {"type": "heading", "text": "Report", "level": 1},
    {"type": "paragraph", "text": "Content here"}
  ],
  "file_name": "report"
}
```

---

## Files Modified

| File | Change | Impact |
|------|--------|--------|
| `server.py` | Made content/slides/sheets required | ✅ No more empty files |
| `Dockerfile` | Added `COPY tools/` | ✅ Tools available in container |
| `README.md` | Added Tool Usage Guide | ✅ Clear documentation |
| `requirements.txt` | Created | ✅ Dependency management |

---

## Reference Documentation

- **How to use tools**: See README [Tool Usage Guide](README.md#tool-usage-guide)
- **Migration guide**: See [REFACTORING.md](REFACTORING.md)
- **Technical details**: See [FIX_SUMMARY.md](FIX_SUMMARY.md)
- **Local testing**: See [DEVELOPMENT.md](DEVELOPMENT.md)

---

## Verification Checklist

After deployment, verify:

- [ ] Docker image built successfully
- [ ] New container started and running
- [ ] Container logs show no errors
- [ ] Tools are importable: `docker exec gen_files_mcp python3 -c "from tools import build_word_document"`
- [ ] Generated files now have content (not empty)

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Docker build fails | `docker build --no-cache -t gen_files_mcp .` |
| Tools not found | Verify `tools/` directory was copied: `docker exec gen_files_mcp ls -la /app/tools/` |
| Still generating empty files | Check you're providing `content`/`slides`/`sheets` parameter |
| Module errors | Rebuild: `docker build -t gen_files_mcp .` |

---

## Testing Tool Examples

### Word Document ✓
```json
{
  "content": [
    {"type": "heading", "text": "Sales Report", "level": 1},
    {"type": "paragraph", "text": "Q1 results below"},
    {"type": "table", "rows": 2, "cols": 2, "data": [["Region", "Sales"], ["North", "$100K"]]}
  ],
  "file_name": "sales_report"
}
```

### Excel Workbook ✓
```json
{
  "sheets": [
    {
      "name": "Data",
      "data": [
        ["Product", "Q1", "Q2"],
        ["Widget", 100, 120]
      ]
    }
  ],
  "file_name": "sales_data"
}
```

### PowerPoint ✓
```json
{
  "slides": [
    {
      "title": "My Presentation",
      "content": [
        {"type": "bullet", "text": "Key point 1"}
      ],
      "layout": "title_and_content"
    }
  ],
  "file_name": "presentation"
}
```

---

## Next: Update Your Workflows

After deploying the fix, remember to:
1. Provide `content` when calling `generate_word()`
2. Provide `sheets` when calling `generate_excel()`
3. Provide `slides` when calling `generate_powerpoint()`
4. Provide `content` when calling `generate_markdown()`

---

## Questions?

- Read [README.md](README.md) Tool Usage Guide
- Check [DEVELOPMENT.md](DEVELOPMENT.md) for setup
- See [test_tools.py](test_tools.py) for examples
- Review [REFACTORING.md](REFACTORING.md) for architecture
