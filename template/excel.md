Generate an Excel workbook using structured sheet and data definitions.

## Parameters

- **sheets** (array): List of sheet definitions  
- **file_name** (string): Workbook filename without extension

## Sheet Definition

```json
{
  "name": "Sheet1",
  "data": [
    ["Header 1", "Header 2", "Header 3"],
    ["Data 1", "Data 2", "Data 3"],
    ["Data 4", "Data 5", "Data 6"]
  ],
  "header_format": {"bold": true, "bg_color": "CCCCCC"},
  "data_format": {"size": 11},
  "column_widths": [15, 20, 15]
}
```

## Features

- Multiple sheets support
- Header row formatting (bold, colors, alignment)
- Data row formatting
- Custom column widths
- Cell alignment and styling

## Example Multi-Sheet Workbook

Create a workbook with multiple sheets containing formatted data tables.
