"""
Tool: export_to_excel.py
Purpose: Convert a JSON file of job objects into a formatted Excel (.xlsx) file.

Usage:
    python tools/export_to_excel.py <input_json_path> [--output <output_xlsx_path>]

Output:
    Writes a formatted .xlsx file (defaults to same path/name as input with .xlsx extension)
    Prints output path to stdout
    Exits with code 0 on success, 1 on failure
"""

import sys
import json
import argparse
import re
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


COLUMN_ORDER = [
    "Title",
    "Company",
    "Job Type",
    "Location",
    "Salary",
    "Experience Level",
    "Category",
    "Skills/Tags",
    "Date Posted",
    "Job URL",
    "Search Term",
    "Page Number",
]

# Light blue header, alternating light grey rows
HEADER_FILL = PatternFill("solid", fgColor="2563EB")  # blue-600
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
ALT_ROW_FILL = PatternFill("solid", fgColor="F1F5F9")  # slate-100


def format_workbook(xlsx_path: Path) -> None:
    wb = load_workbook(xlsx_path)
    ws = wb.active

    # --- Header row ---
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=False)

    # Freeze header row
    ws.freeze_panes = "A2"

    # --- Auto-size columns (capped at 60) ---
    for col_idx, col_cells in enumerate(ws.columns, start=1):
        col_letter = get_column_letter(col_idx)
        max_len = max(
            (len(str(cell.value)) if cell.value is not None else 0 for cell in col_cells),
            default=10,
        )
        ws.column_dimensions[col_letter].width = min(max_len + 2, 60)

    # --- Alternating row fill + hyperlinks on Job URL column ---
    url_col_idx = COLUMN_ORDER.index("Job URL") + 1  # 1-based
    url_col_letter = get_column_letter(url_col_idx)

    for row_idx in range(2, ws.max_row + 1):
        fill = ALT_ROW_FILL if row_idx % 2 == 0 else None
        for col_idx in range(1, len(COLUMN_ORDER) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.alignment = Alignment(vertical="top", wrap_text=False)
            if fill:
                cell.fill = fill

        # Hyperlink on Job URL cell
        url_cell = ws.cell(row=row_idx, column=url_col_idx)
        if url_cell.value and str(url_cell.value).startswith("http"):
            url_cell.hyperlink = str(url_cell.value)
            url_cell.font = Font(color="2563EB", underline="single")

    # Enable auto-filter on header row
    ws.auto_filter.ref = ws.dimensions

    wb.save(xlsx_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export job JSON to formatted Excel")
    parser.add_argument("input_json", help="Path to the input JSON file")
    parser.add_argument("--output", help="Output .xlsx path (optional)")
    args = parser.parse_args()

    input_path = Path(args.input_json)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    # Determine output path
    if args.output:
        out_path = Path(args.output)
    else:
        out_path = input_path.with_suffix(".xlsx")

    # Load JSON
    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    if not data:
        print("Error: JSON file is empty.", file=sys.stderr)
        sys.exit(1)

    # Build DataFrame with consistent column order
    df = pd.DataFrame(data)
    for col in COLUMN_ORDER:
        if col not in df.columns:
            df[col] = ""
    df = df[COLUMN_ORDER]

    # Write raw Excel first
    df.to_excel(out_path, index=False, engine="openpyxl")

    # Apply formatting
    format_workbook(out_path)

    print(f"Exported {len(df)} rows -> {out_path}")


if __name__ == "__main__":
    main()
