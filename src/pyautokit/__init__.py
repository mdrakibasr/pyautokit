"""PyAutoKit — Reusable open-source Python automation toolkit."""

__version__ = "1.0.0"

from .files import (
    batch_rename,
    find_duplicates,
    organize_by_extension,
    safe_copy_tree,
)
from .data import (
    csv_to_json,
    json_to_csv,
    filter_csv_rows,
    merge_csv_files,
)
from .workflow import (
    retry,
    Workflow,
    WorkflowResult,
    load_config,
    setup_logger,
)
from .media import (
    batch_resize_images,
    merge_pdfs,
    extract_pdf_text,
)
from .http_client import http_get_json, http_post_json

__all__ = [
    "__version__",
    "batch_rename",
    "find_duplicates",
    "organize_by_extension",
    "safe_copy_tree",
    "csv_to_json",
    "json_to_csv",
    "filter_csv_rows",
    "merge_csv_files",
    "retry",
    "Workflow",
    "WorkflowResult",
    "load_config",
    "setup_logger",
    "batch_resize_images",
    "merge_pdfs",
    "extract_pdf_text",
    "http_get_json",
    "http_post_json",
]
