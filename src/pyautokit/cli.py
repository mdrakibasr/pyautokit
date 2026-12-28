"""Command-line interface for PyAutoKit."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .data import csv_to_json, json_to_csv
from .files import batch_rename, find_duplicates, organize_by_extension
from .media import batch_resize_images, merge_pdfs


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pyautokit", description="PyAutoKit — Open-Source Python Automation Toolkit")
    p.add_argument("--version", action="version", version=f"pyautokit {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("rename", help="Batch rename files in a directory")
    r.add_argument("folder")
    r.add_argument("--prefix", default="")
    r.add_argument("--suffix", default="")
    r.add_argument("--apply", action="store_true", help="Apply changes (default is dry-run)")

    o = sub.add_parser("organize", help="Organize files by extension")
    o.add_argument("folder")
    o.add_argument("--apply", action="store_true", help="Apply changes (default is dry-run)")

    d = sub.add_parser("duplicates", help="Find exact duplicate files using SHA-256")
    d.add_argument("folder")

    c2j = sub.add_parser("csv-to-json", help="Convert CSV file to JSON")
    c2j.add_argument("src")
    c2j.add_argument("dst")

    j2c = sub.add_parser("json-to-csv", help="Convert JSON file to CSV")
    j2c.add_argument("src")
    j2c.add_argument("dst")

    pm = sub.add_parser("pdf-merge", help="Merge multiple PDF files")
    pm.add_argument("output")
    pm.add_argument("inputs", nargs="+")

    ib = sub.add_parser("img-batch", help="Batch resize and convert images")
    ib.add_argument("input_dir")
    ib.add_argument("output_dir")
    ib.add_argument("--width", type=int, default=1280)
    ib.add_argument("--format", default="WEBP")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "rename":
        res = batch_rename(args.folder, prefix=args.prefix, suffix=args.suffix, dry_run=not args.apply)
        print(json.dumps({"dry_run": not args.apply, "changes": res}, indent=2))
    elif args.cmd == "organize":
        res = organize_by_extension(args.folder, dry_run=not args.apply)
        print(json.dumps({"dry_run": not args.apply, "moves": res}, indent=2))
    elif args.cmd == "duplicates":
        print(json.dumps(find_duplicates(args.folder), indent=2))
    elif args.cmd == "csv-to-json":
        n = csv_to_json(args.src, args.dst)
        print(f"Converted {n} rows -> {args.dst}")
    elif args.cmd == "json-to-csv":
        n = json_to_csv(args.src, args.dst)
        print(f"Converted {n} rows -> {args.dst}")
    elif args.cmd == "pdf-merge":
        pages = merge_pdfs(args.inputs, args.output)
        print(f"Merged {len(args.inputs)} PDFs ({pages} pages) -> {args.output}")
    elif args.cmd == "img-batch":
        files = batch_resize_images(args.input_dir, args.output_dir, max_width=args.width, fmt=args.format)
        print(f"Processed {len(files)} images -> {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
