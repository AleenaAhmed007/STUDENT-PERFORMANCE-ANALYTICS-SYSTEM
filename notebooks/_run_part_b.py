"""Execute Project_Analysis.ipynb code cells headlessly (Agg backend)."""
from __future__ import annotations

import json
import traceback
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

nb_path = Path(__file__).resolve().parent / "Project_Analysis.ipynb"
nb = json.loads(nb_path.read_text(encoding="utf-8"))

# Provide display() for non-notebook execution
try:
    from IPython.display import display
except ImportError:
    def display(obj):
        print(obj)

ns = {"display": display, "__name__": "__main__"}

failed = []
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    source = "".join(cell.get("source", []))
    if not source.strip():
        continue
    try:
        exec(compile(source, f"cell_{i}", "exec"), ns)
        print(f"[OK] cell {i}")
    except Exception:
        failed.append(i)
        print(f"[FAIL] cell {i}")
        traceback.print_exc()
        break

if failed:
    raise SystemExit(1)

out = Path(__file__).resolve().parents[1] / "data" / "processed" / "students_clean.csv"
print("Processed exists:", out.exists(), "rows check via pandas in ns:", "students" in ns)
if "students" in ns:
    print("students shape:", ns["students"].shape)
print("Part B execution finished successfully.")
