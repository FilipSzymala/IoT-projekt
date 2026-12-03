"""Wykonuje notebook i zapisuje samodzielny podgląd HTML."""
from pathlib import Path
from tempfile import NamedTemporaryFile
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter

root = Path(__file__).resolve().parent
path = root / "analiza_powietrza.ipynb"
notebook = nbformat.read(path, as_version=4)
NotebookClient(notebook, timeout=300, kernel_name="python3",
               resources={"metadata": {"path": str(root)}}).execute()
nbformat.validate(notebook)
nbformat.write(notebook, path)
exporter = HTMLExporter(language_code="pl", raw_template="""{% extends 'lab/index.html.j2' %}
{% block html_head_js %}{% endblock %}
{% block html_head_js_mathjax %}{% endblock %}
{% block html_head_js_mermaidjs %}{% endblock %}""")
html, _ = exporter.from_notebook_node(notebook, resources={
    "metadata": {"name": "Jakość powietrza w Pekinie — prognoza PM2.5"},
})
with NamedTemporaryFile(dir=root, suffix=".html", mode="w", encoding="utf-8",
                        delete=False) as temporary:
    temporary.write(html)
draft = Path(temporary.name)
try:
    draft.chmod(0o644)
    draft.replace(root / "raport.html")
finally:
    draft.unlink(missing_ok=True)
print("Zapisano wykonany notebook i raport.html")
