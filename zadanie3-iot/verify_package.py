"""Sprawdza wykonany raport i pakuje wyłącznie pliki projektu."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import nbformat

root = Path(__file__).resolve().parent
notebook = nbformat.read(root / "analiza_powietrza.ipynb", as_version=4)
nbformat.validate(notebook)
code = [cell for cell in notebook.cells if cell.cell_type == "code"]
assert all(cell.execution_count is not None for cell in code)
assert not any(output.output_type == "error" for cell in code for output in cell.outputs)
assert sum("image/png" in output.get("data", {}) for cell in code for output in cell.outputs) == 5
assert len(list((root / "outputs").glob("*.png"))) == 5
assert "Drzewo decyzyjne" in (root / "raport.html").read_text(encoding="utf-8")

files = [path for path in root.iterdir() if path.is_file()]
files += [path for folder in ["data", "outputs"] for path in (root / folder).iterdir()
          if path.is_file() and path.name != "source.zip"]
archive = root.parent / "zadanie3-air-quality.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as zip_file:
    for path in sorted(files):
        zip_file.write(path, Path(root.name) / path.relative_to(root))
with ZipFile(archive) as zip_file:
    assert zip_file.testzip() is None
    print(f"ZIP: {len(zip_file.namelist())} plików, {archive.stat().st_size} bajtów")
print(f"OK: {len(code)} wykonanych komórek kodu, 5 wykresów, brak błędów.")
