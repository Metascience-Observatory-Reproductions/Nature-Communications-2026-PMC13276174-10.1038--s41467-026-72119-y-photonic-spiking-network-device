"""Transcribe sheet "Fig. S9" of the Source Data workbook to fig_s9.csv (one-off; needs openpyxl).

The sheet has no header row: row 1 already holds data. Columns are therefore named by their Excel
letters (A..AB) and `sheet_row` is the Excel row number. Empty cells stay empty; numbers are written
with repr(), so every value is exactly the number stored in the workbook.

Run:  python transcribe.py     (reads sources/41467_2026_72119_MOESM3_ESM.xlsx)
"""
import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "41467_2026_72119_MOESM3_ESM.xlsx",
                            read_only=True, data_only=True)
rows = list(wb["Fig. S9"].iter_rows(values_only=True))
ncol = max(len(r) for r in rows)
with open(HERE / "fig_s9.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sheet_row"] + [get_column_letter(c + 1) for c in range(ncol)])
    for i, r in enumerate(rows, start=1):
        w.writerow([i] + ["" if (c >= len(r) or r[c] is None) else repr(r[c]) for c in range(ncol)])
print(f"{len(rows)} rows x {ncol} columns written to fig_s9.csv")
