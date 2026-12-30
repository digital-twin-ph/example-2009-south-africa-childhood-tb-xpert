"""Write the workbook's sheet as CSV, and the codebook's descriptions as a data dictionary, changing no value.

Run from the repository root with an isolated interpreter that has openpyxl:

    python -I scripts/convert.py

source/Diagnostic accuracy_minimalist dataset_2nd revision.xlsx is the file Dryad publishes (doi:10.5061/dryad.tt29d).
Its one sheet has 1,214 rows, one per admission episode, and 15 columns. Each cell is written as the workbook stores
it: a whole number as an integer, text as it is. The results are words in the file ("negative for mtb", "mott") where
the codebook gives codes (0, 1, .m, .c, .n), and one column, Xpert_GW_1, writes them as the codebook's codes do
("-ve", "+ve", ".m", ".i"). Nothing is recoded here: the workflows read the file as it is.

The dictionary has one row per column of the file. Its label and description are the codebook's
(source/README_for_Diagnostic accuracy_minimalist dataset_2nd revision.docx), and where the file and the codebook
differ the description says so, with the counts. Every column is stated as nominal, categories in no order, but
Admission_Event, which is ordinal, and the identifier, which names each row.
"""
import collections
import csv
import hashlib
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "source" / "Diagnostic accuracy_minimalist dataset_2nd revision.xlsx"
DATA = ROOT / "data" / "xpert-children-admissions.csv"
DICTIONARY = ROOT / "data" / "xpert-children-admissions_dictionary.csv"
ID = "nonymised study_Identification_Number"

SAMPLE = {"IS_1": "first induced sputum sample", "IS_2": "second induced sputum sample",
          "GW_1": "first gastric washing sample", "GW_2": "second gastric washing sample"}
CODEBOOK = {"Admission_Event": ("Admission episode", "1=first admission, 2=second admission, 3=third admission, 4=fourth admission"),
            ID: ("Anonymized study identification number", "The codebook names it Study_Identification_Number."),
            "Arm": ("Arm", "Placebo and Intervention arm")}
for s, words in SAMPLE.items():
    CODEBOOK[f"AAFB_{s}"] = (f"Smear microscopy, {words}", "0=negative result, 1=positive result, .m=missing result")
    CODEBOOK[f"MTB_Culture_{s}"] = (f"Mycobacterial culture for Mycobacterium tuberculosis (MTB), {words}",
                                    "0=Negative, 1=positive, .m=missing, .c=contaminated, .n=Mycobacteria other than MTB (MOTT)")
    CODEBOOK[f"Xpert_{s}"] = (f"Xpert MTB/RIF assay, {words}",
                              "0=negative, 1=positive, .i=invalid result as provided by GeneXpert device, .m=missing result "
                              "(mainly due to stock-out of mitogen reagent during trial conduct)")


def counts(rows, j):
    c = collections.Counter(row[j] for row in rows)
    return ", ".join(f'"{v}" {n}' for v, n in sorted(c.items(), key=lambda kv: -kv[1]))


def finding(name, rows, j):
    """Where the file differs from the codebook, in the file's own values and counts."""
    if name == ID:
        return (f"The file's header reads \"{ID}\", its first letter missing. {len(set(r[j] for r in rows))} values, one a "
                "row: an admission episode, not a child. Nothing in the file links a child's episodes.")
    if name == "Arm":
        return f"The file holds {counts(rows, j)}. Which of 0 and 1 is placebo is not stated."
    if name == "Admission_Event":
        return f"The file holds {counts(rows, j)}."
    if name == "Xpert_GW_1":
        return (f"The file holds {counts(rows, j)}: the codebook's codes for missing and invalid, and -ve and +ve, where "
                "the other three Xpert columns write no mtb, mtb present, missing and invalid.")
    return f"The file holds words, not the codebook's codes: {counts(rows, j)}."


def main() -> int:
    workbook = openpyxl.load_workbook(SOURCE, read_only=True, data_only=True)
    rows = list(workbook.worksheets[0].iter_rows(values_only=True))
    header, body = rows[0], rows[1:]
    if any(name is None for name in header):
        raise SystemExit("a column has no name")
    if set(header) != set(CODEBOOK):
        raise SystemExit(f"columns differ from the codebook map: {set(header) ^ set(CODEBOOK)}")
    DATA.parent.mkdir(exist_ok=True)
    with DATA.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        for row in body:
            writer.writerow(["" if v is None else str(v) for v in row])
    with DICTIONARY.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["variable", "label", "description", "scale", "source"])
        for j, name in enumerate(header):
            label, codes = CODEBOOK[name]
            scale = "ordinal" if name == "Admission_Event" else "" if name == ID else "nominal"
            writer.writerow([name, label, f"{codes.rstrip('.')}. {finding(name, body, j)}", scale,
                             "The codebook; the finding counted from the file"])
    for path in (DATA, DICTIONARY):
        print(f"{path.relative_to(ROOT)}: {path.stat().st_size} bytes, sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    print(f"{len(body)} rows, {len(header)} columns")
    return 0


if __name__ == "__main__":
    sys.exit(main())
