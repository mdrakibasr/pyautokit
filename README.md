# PyAutoKit

![PyAutoKit Banner](assets/banner.png)

**Reusable open-source Python automation toolkit & CLI** for file/folder automation, CSV/JSON pipelines, PDF processing, batch image optimization, resilient HTTP requests, and composable workflows.

## Architecture

```mermaid
flowchart LR
    CLI[pyautokit CLI / Python API] --> Files[files.py: Rename, Organize, SHA-256]
    CLI --> Data[data.py: CSV / JSON Pipelines]
    CLI --> Media[media.py: Pillow & pypdf]
    CLI --> HTTP[http_client.py: Retry JSON Client]
    CLI --> WF[workflow.py: Composable Runner + Logging]
```

## Key Features
- **Safe File Automation:** Dry-run batch renaming, SHA-256 duplicate detection, extension-based organization, and metadata-preserving tree backups.
- **Data Pipelines:** UTF-8 CSV↔JSON conversion, predicate row filtering, and multi-file CSV merging.
- **Document & Image Processing:** Batch image resizing/WebP/JPEG conversion (originals preserved) plus PDF merging and text extraction.
- **Workflow Engine:** Composable multi-step `Workflow` runner with shared context, timing metrics, `@retry` exponential backoff, and structured logging.
- **20 Tested Automation Recipes:** Ready-to-use recipes in `recipes/recipes_catalog.py`.
- **CLI Included:** `pyautokit rename | organize | duplicates | csv-to-json | json-to-csv | pdf-merge | img-batch`.

## Installation
```bash
git clone https://github.com/mdrakibasr/pyautokit.git
cd pyautokit
pip install -e .
```

## Quick Start
```python
from pyautokit import Workflow, batch_rename, find_duplicates

print(batch_rename("./downloads", prefix="2026_", dry_run=True))
print(find_duplicates("./downloads"))
```

## Testing
```bash
python tests/test_pyautokit.py
```

## Security & Privacy
- 100% local execution; zero telemetry.
- Destructive file operations default to `dry_run=True` and refuse to overwrite existing files.
- See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Known Limitations
- Excel `.xlsx` binary styling requires optional `openpyxl`; core CSV/JSON uses Python's standard library.
- Browser automation recipes require optional `playwright` installation.

## License
MIT License — see [LICENSE](LICENSE).
