Generate a Markdown document using structured content definitions.

## Parameters

- **content** (array): List of markdown content items
- **file_name** (string): Markdown filename without extension

## Content Item Types

### Heading
```json
{"type": "heading", "text": "Title", "level": 1}
```

### Paragraph
```json
{"type": "paragraph", "text": "Regular paragraph text"}
```

### Table
```json
{"type": "table", "headers": ["Header 1", "Header 2"], "rows": [["Data 1", "Data 2"], ["Data 3", "Data 4"]]}
```

### List (Unordered)
```json
{"type": "list", "items": ["Item 1", "Item 2"], "ordered": false}
```

### List (Ordered)
```json
{"type": "list", "items": ["First", "Second"], "ordered": true}
```

### Code Block
```json
{"type": "code", "text": "code snippet", "language": "python"}
```

### Blockquote
```json
{"type": "quote", "text": "quoted text"}
```

### Image
```json
{"type": "image", "url": "path/to/image.png", "alt": "Image description"}
```

### Link
```json
{"type": "link", "text": "Link text", "url": "http://example.com"}
```

### Horizontal Rule
```json
{"type": "hr"}
```

## Example Document

Create a markdown document with headings, tables, lists, and code blocks using JSON-based content definitions.
