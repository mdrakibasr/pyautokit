import sys
import tempfile
from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recipes"))

import recipes_catalog as rc
from pyautokit.cli import main as cli_main


def _make_pdf(path: Path, text: str) -> None:
    c = canvas.Canvas(str(path))
    c.drawString(72, 720, text)
    c.save()


def test_all_20_recipes_and_cli() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        fdir = root / "files"
        fdir.mkdir()
        (fdir / "sales report.txt").write_text("hello", encoding="utf-8")
        (fdir / "dup_a.txt").write_text("same-content", encoding="utf-8")
        (fdir / "dup_b.txt").write_text("same-content", encoding="utf-8")

        assert len(rc.recipe_01_dry_run_prefix_rename(fdir)) == 3
        assert len(rc.recipe_02_apply_clean_spaces_rename(fdir)) == 1
        assert len(rc.recipe_03_find_exact_duplicates(fdir)) == 1
        assert len(rc.recipe_04_preview_folder_organization(fdir)) == 3
        assert len(rc.recipe_07_file_integrity_manifest(fdir)) == 3
        assert rc.recipe_06_backup_folder_tree(fdir, root / "backup") == 3
        assert len(rc.recipe_05_apply_folder_organization(fdir)) == 3

        csv1 = root / "m1.csv"
        csv2 = root / "m2.csv"
        csv1.write_text("item,amount\nA,120\nB,40\n", encoding="utf-8")
        csv2.write_text("item,amount\nC,200\n", encoding="utf-8")
        assert rc.recipe_08_convert_csv_to_json(csv1, root / "m1.json") == 2
        assert rc.recipe_09_convert_json_to_csv(root / "m1.json", root / "back.csv") == 2
        assert rc.recipe_10_filter_high_value_rows(csv1, root / "hi.csv") == 1
        assert rc.recipe_11_merge_monthly_csvs([csv1, csv2], root / "all.csv") == 3

        idir = root / "imgs"
        idir.mkdir()
        Image.new("RGB", (1400, 900), (30, 80, 160)).save(idir / "sample.png")
        assert len(rc.recipe_12_batch_webp_optimizer(idir, root / "webp")) == 1
        assert len(rc.recipe_13_batch_jpeg_thumbnails(idir, root / "thumbs")) == 1

        p1, p2 = root / "p1.pdf", root / "p2.pdf"
        _make_pdf(p1, "PyAutoKit Page One")
        _make_pdf(p2, "PyAutoKit Page Two")
        assert rc.recipe_14_merge_pdf_packet([p1, p2], root / "merged.pdf") == 2
        assert "Page One" in rc.recipe_15_extract_pdf_audit_text(root / "merged.pdf")

        cfg = rc.recipe_16_load_app_config(root / "missing.json")
        assert cfg["dry_run"] is True

        state = {"n": 0}
        def flaky():
            state["n"] += 1
            if state["n"] < 2:
                raise RuntimeError("transient")
            return "ok"
        assert rc.recipe_17_resilient_retry_task(flaky) == "ok"

        wf_res = rc.recipe_18_chained_data_pipeline(csv1, root / "wf.json", root / "wf_f.csv")
        assert wf_res.succeeded and wf_res.steps_completed == ["to_json", "filter"]
        assert rc.recipe_19_structured_audit_log("verified") == "verified"
        rep = rc.recipe_20_export_duplicate_report_json(root / "backup", root / "dups.json")
        assert rep.exists()

        # CLI check
        assert cli_main(["duplicates", str(root / "backup")]) == 0


if __name__ == "__main__":
    test_all_20_recipes_and_cli()
    print("ALL 20 RECIPES + CLI INTEGRATION TESTS PASSED")
