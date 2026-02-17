Generate a PowerPoint presentation using structured slide definitions.

## Parameters

- **title** (string, optional): Presentation title
- **slides** (array): List of slide definitions
- **file_name** (string): Presentation filename without extension

## Slide Definition

### Title Slide
```json
{
  "title": "Presentation Title",
  "subtitle": "Subtitle",
  "layout": "title_slide"
}
```

### Content Slide
```json
{
  "title": "Slide Title",
  "content": [
    {"type": "bullet", "text": "First bullet point"},
    {"type": "bullet", "text": "Second bullet point"}
  ],
  "layout": "title_and_content"
}
```

## Layout Options

- **title_slide**: Title and subtitle
- **title_and_content**: Title with bulleted content
- **blank**: Blank slide

## Features

- Multiple slides with different layouts
- Bulleted and numbered content
- Text formatting (bold, italic, size, color)
- Hierarchical bullet points (using level property)

## Example Presentation

Create a multi-slide presentation with title slide, content slides, and formatted text.
