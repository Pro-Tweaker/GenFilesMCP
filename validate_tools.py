#!/usr/bin/env python3
"""Quick validation that all tools are properly importable."""

try:
    from tools import build_word_document, build_excel_document, build_powerpoint_document, build_markdown_document
    print("✓ All tools imported successfully")
    print("✓ Word tools available")
    print("✓ Excel tools available")
    print("✓ PowerPoint tools available")
    print("✓ Markdown tools available")
except ImportError as e:
    print(f"✗ Import error: {e}")
    exit(1)
