"""20 Reusable, Tested Python Automation Recipes powered by PyAutoKit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from pyautokit import (
    Workflow,
    batch_rename,
    batch_resize_images,
    csv_to_json,
    extract_pdf_text,
    filter_csv_rows,
    find_duplicates,
    json_to_csv,
    load_config,
    merge_csv_files,
    merge_pdfs,
    organize_by_extension,
    retry,
    safe_copy_tree,
    setup_logger,
)
from pyautokit.files import sha256_file


def recipe_01_dry_run_prefix_rename(folder: Path, prefix: str = "2026_") -> List:
    return batch_rename(folder, prefix=prefix, dry_run=True)

def recipe_02_apply_clean_spaces_rename(folder: Path) -> List:
    return batch_rename(folder, replace_from=" ", replace_to="_", dry_run=False)

def recipe_03_find_exact_duplicates(folder: Path) -> Dict[str, List[str]]:
    return find_duplicates(folder, recursive=True)

def recipe_04_preview_folder_organization(folder: Path) -> List:
    return organize_by_extension(folder, dry_run=True)

def recipe_05_apply_folder_organization(folder: Path) -> List:
    return organize_by_extension(folder, dry_run=False)

def recipe_06_backup_folder_tree(src: Path, dst: Path) -> int:
    return safe_copy_tree(src, dst)

def recipe_07_file_integrity_manifest(folder: Path) -> Dict[str, str]:
    return {p.name: sha256_file(p) for p in sorted(folder.iterdir()) if p.is_file()}

def recipe_08_convert_csv_to_json(csv_path: Path, json_path: Path) -> int:
    return csv_to_json(csv_path, json_path)

def recipe_09_convert_json_to_csv(json_path: Path, csv_path: Path) -> int:
    return json_to_csv(json_path, csv_path)

def recipe_10_filter_high_value_rows(csv_path: Path, out_path: Path, col: str = "amount", threshold: float = 100.0) -> int:
    return filter_csv_rows(csv_path, out_path, lambda r: float(r.get(col, 0)) >= threshold)

def recipe_11_merge_monthly_csvs(paths: List[Path], out_path: Path) -> int:
    return merge_csv_files(paths, out_path)

def recipe_12_batch_webp_optimizer(in_dir: Path, out_dir: Path) -> List[str]:
    return batch_resize_images(in_dir, out_dir, max_width=1024, fmt="WEBP", quality=82)

def recipe_13_batch_jpeg_thumbnails(in_dir: Path, out_dir: Path) -> List[str]:
    return batch_resize_images(in_dir, out_dir, max_width=400, fmt="JPEG", quality=80)

def recipe_14_merge_pdf_packet(pdfs: List[Path], out_pdf: Path) -> int:
    return merge_pdfs(pdfs, out_pdf)

def recipe_15_extract_pdf_audit_text(pdf_path: Path) -> str:
    return extract_pdf_text(pdf_path)

def recipe_16_load_app_config(cfg_path: Path) -> Dict[str, Any]:
    return load_config(cfg_path, defaults={"retries": 3, "dry_run": True})

def recipe_17_resilient_retry_task(flaky_fn):
    @retry(attempts=3, delay_seconds=0.01, backoff=1.0)
    def _run():
        return flaky_fn()
    return _run()

def recipe_18_chained_data_pipeline(csv_in: Path, json_out: Path, csv_filtered: Path):
    wf = (
        Workflow("csv-pipeline")
        .add_step("to_json", lambda ctx: csv_to_json(ctx["csv_in"], ctx["json_out"]))
        .add_step("filter", lambda ctx: filter_csv_rows(ctx["csv_in"], ctx["csv_filtered"], lambda r: float(r["amount"]) > 50))
    )
    return wf.run({"csv_in": csv_in, "json_out": json_out, "csv_filtered": csv_filtered})

def recipe_19_structured_audit_log(msg: str) -> str:
    log = setup_logger("pyautokit.audit")
    log.info(msg)
    return msg

def recipe_20_export_duplicate_report_json(folder: Path, report_path: Path) -> Path:
    dups = find_duplicates(folder)
    report_path.write_text(json.dumps({"duplicates": dups, "groups": len(dups)}, indent=2), encoding="utf-8")
    return report_path
