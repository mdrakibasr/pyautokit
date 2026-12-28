"""CSV, JSON, and spreadsheet-compatible data automation utilities."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Callable, Dict, List


def csv_to_json(csv_path: Path | str, json_path: Path | str, indent: int = 2) -> int:
    """Convert a CSV file to a UTF-8 JSON array of objects."""
    src, dst = Path(csv_path), Path(json_path)
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(rows, indent=indent, ensure_ascii=False), encoding="utf-8")
    return len(rows)


def json_to_csv(json_path: Path | str, csv_path: Path | str) -> int:
    """Convert a JSON list of flat dicts to a UTF-8 CSV file."""
    src, dst = Path(json_path), Path(csv_path)
    data = json.loads(src.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("JSON input must be a non-empty list of objects")
    fieldnames = list(data[0].keys())
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    return len(data)


def filter_csv_rows(
    csv_path: Path | str,
    out_path: Path | str,
    predicate: Callable[[Dict[str, str]], bool],
) -> int:
    """Filter rows from a CSV file using a Python predicate function."""
    src, dst = Path(csv_path), Path(out_path)
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        kept = [row for row in reader if predicate(row)]
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(kept)
    return len(kept)


def merge_csv_files(csv_paths: List[Path | str], out_path: Path | str) -> int:
    """Merge multiple CSV files sharing the same header into one file."""
    if not csv_paths:
        raise ValueError("At least one CSV file is required")
    all_rows: List[Dict[str, Any]] = []
    fieldnames: List[str] = []
    for p in csv_paths:
        with Path(p).open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not fieldnames and reader.fieldnames:
                fieldnames = list(reader.fieldnames)
            all_rows.extend(reader)
    dst = Path(out_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)
    return len(all_rows)
