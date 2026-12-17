"""
csv - CSV File Reading and Writing Module for X++
"""

import csv as _csv
import io as _io
import os as _os
from . import XModule

def reader(csv_str_or_path, delimiter=","):
    """Reads CSV content from file path or raw string."""
    if "\n" not in csv_str_or_path and _os.path.exists(csv_str_or_path):
        with open(csv_str_or_path, "r", encoding="utf-8", errors="replace") as f:
            return list(_csv.reader(f, delimiter=delimiter))
    return list(_csv.reader(_io.StringIO(csv_str_or_path), delimiter=delimiter))

def writer(rows, delimiter=","):
    output = _io.StringIO()
    w = _csv.writer(output, delimiter=delimiter)
    for r in rows:
        w.writerow(r)
    return output.getvalue()

def write_file(filepath, rows, delimiter=","):
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        w = _csv.writer(f, delimiter=delimiter)
        for r in rows:
            w.writerow(r)

# --- v0.5.0 Level-Up: Dict CSV & Markdown Table Export ---
def read_dicts(csv_str_or_path, delimiter=","):
    rows = reader(csv_str_or_path, delimiter=delimiter)
    if not rows:
        return []
    headers = rows[0]
    return [{headers[i]: (r[i] if i < len(r) else "") for i in range(len(headers))} for r in rows[1:]]

def write_dicts(dicts, delimiter=","):
    if not dicts:
        return ""
    headers = list(dicts[0].keys())
    rows = [headers] + [[d.get(h, "") for h in headers] for d in dicts]
    return writer(rows, delimiter=delimiter)

def to_markdown_table(rows):
    if not rows:
        return ""
    headers = rows[0]
    sep = ["---"] * len(headers)
    lines = ["| " + " | ".join(map(str, headers)) + " |", "| " + " | ".join(sep) + " |"]
    for r in rows[1:]:
        lines.append("| " + " | ".join(map(str, r)) + " |")
    return "\n".join(lines)

def append_row(filepath, row, delimiter=","):
    with open(filepath, "a", encoding="utf-8", newline="") as f:
        _csv.writer(f, delimiter=delimiter).writerow(row)

def append_dicts(filepath, dicts, delimiter=","):
    if not dicts:
        return
    exists = _os.path.isfile(filepath) and _os.path.getsize(filepath) > 0
    headers = list(dicts[0].keys())
    with open(filepath, "a", encoding="utf-8", newline="") as f:
        w = _csv.DictWriter(f, fieldnames=headers, delimiter=delimiter)
        if not exists:
            w.writeheader()
        w.writerows(dicts)

EXPORT = XModule(
    "csv",
    reader=reader, writer=writer, write_file=write_file,
    append_row=append_row, append_dicts=append_dicts,
    read_dicts=read_dicts, write_dicts=write_dicts, to_markdown_table=to_markdown_table
)
