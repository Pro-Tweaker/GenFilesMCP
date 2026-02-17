Generate a Word document using structured content definitions. Supports formatted headings, paragraphs, tables, lists, images, and page breaks.

## Parameters

- **title** (string, optional): Document title
- **author** (string, optional): Document author  
- **content** (array): List of content items

## Content Item Types

### Heading
```json
{"type": "heading", "text": "Title", "level": 1, "bold": true, "size": 24, "color": "003366"}
```

### Paragraph
```json
{"type": "paragraph", "text": "Text", "size": 12, "bold": false, "italic": false, "color": "000000"}
```

### Table
```json
{"type": "table", "rows": 2, "cols": 3, "data": [["H1", "H2", "H3"], ["D1", "D2", "D3"]], "header_format": {"bold": true}}
```

### List
```json
{"type": "list", "items": ["Item 1", "Item 2"], "style": "bullet"}
```

### Page Break
```json
{"type": "page_break"}
```

### Image
```json
{"type": "image", "path": "/path/image.png", "width": 5}
```

## Example

Create a report with headings, tables, and lists using JSON-based content definitions.
