"""File and folder automation utilities with dry-run safety."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple


DEFAULT_EXTENSION_MAP: Dict[str, str] = {
    ".pdf": "PDFs",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".md": "Documents",
    ".csv": "Spreadsheets",
    ".xlsx": "Spreadsheets",
    ".png": "Images",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".webp": "Images",
    ".zip": "Archives",
    ".mp4": "Videos",
    ".mp3": "Audio",
}


def sha256_file(path: Path, chunk_size: int = 65536) -> str:
    """Compute hex SHA-256 digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def batch_rename(
    folder: Path | str,
    prefix: str = "",
    suffix: str = "",
    replace_from: str = "",
    replace_to: str = "",
    dry_run: bool = True,
) -> List[Tuple[str, str]]:
    """Batch rename files in a directory with safe dry-run preview."""
    root = Path(folder)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root}")
    plan: List[Tuple[str, str]] = []
    for p in sorted(root.iterdir()):
        if not p.is_file():
            continue
        stem = p.stem
        if replace_from:
            stem = stem.replace(replace_from, replace_to)
        new_name = f"{prefix}{stem}{suffix}{p.suffix}"
        if new_name != p.name:
            plan.append((p.name, new_name))
            if not dry_run:
                target = root / new_name
                if target.exists():
                    raise FileExistsError(f"Refusing to overwrite existing file: {target}")
                p.rename(target)
    return plan


def find_duplicates(folder: Path | str, recursive: bool = True) -> Dict[str, List[str]]:
    """Detect exact duplicate files by SHA-256 digest."""
    root = Path(folder)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root}")
    iterator = root.rglob("*") if recursive else root.iterdir()
    by_hash: Dict[str, List[str]] = {}
    for p in sorted(iterator):
        if p.is_file():
            digest = sha256_file(p)
            by_hash.setdefault(digest, []).append(str(p.relative_to(root)))
    return {k: v for k, v in by_hash.items() if len(v) > 1}


def organize_by_extension(
    folder: Path | str,
    mapping: Optional[Dict[str, str]] = None,
    dry_run: bool = True,
) -> List[Tuple[str, str]]:
    """Organize top-level files into subfolders by extension."""
    root = Path(folder)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root}")
    rules = mapping or DEFAULT_EXTENSION_MAP
    moves: List[Tuple[str, str]] = []
    for p in sorted(root.iterdir()):
        if p.is_file():
            dest_name = rules.get(p.suffix.lower())
            if not dest_name:
                continue
            rel_target = f"{dest_name}/{p.name}"
            moves.append((p.name, rel_target))
            if not dry_run:
                dest_dir = root / dest_name
                dest_dir.mkdir(parents=True, exist_ok=True)
                target = dest_dir / p.name
                if not target.exists():
                    shutil.move(str(p), str(target))
    return moves


def safe_copy_tree(src: Path | str, dst: Path | str) -> int:
    """Copy directory tree preserving metadata; returns count of files copied."""
    src_p, dst_p = Path(src), Path(dst)
    if not src_p.is_dir():
        raise FileNotFoundError(f"Source directory not found: {src_p}")
    count = 0
    for p in src_p.rglob("*"):
        if p.is_file():
            rel = p.relative_to(src_p)
            out = dst_p / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, out)
            count += 1
    return count
