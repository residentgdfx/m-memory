#!/usr/bin/env bash
# Requires pandoc, LibreOffice and Python 3 with python-docx.
set -euo pipefail
cd "$(dirname "$0")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
pandoc --print-default-data-file reference.docx >"$tmp/base.docx"
python layout.py "$tmp/base.docx" "$tmp/reference.docx"
python - "$tmp" <<'PYDOC'
from pathlib import Path
import sys
source = Path("PAPER.md").read_text()
_, body = source.split("\n", 1)
body = body.split("## Abstract", 1)[1]
metadata = """---
title: "M: Inheriting Experience Without Inheriting Its Authority"
subtitle: "A successor-side protocol for associative AI memory"
date: "Research proposal and mechanism pilot | Version 0.2 | 11 December 2026"
---
"""
Path(sys.argv[1], "manuscript.md").write_text(metadata + "\n## Abstract" + body)
PYDOC
pandoc --from=markdown --standalone --resource-path="$PWD" --reference-doc="$tmp/reference.docx" \
  "$tmp/manuscript.md" -o "$tmp/M-Memory.docx"
python3 - "$tmp/M-Memory.docx" <<'PYTABLE'
import sys
from docx import Document
from docx.oxml import OxmlElement
from docx.shared import Mm
path = sys.argv[1]
doc = Document(path)
for table in doc.tables:
    if table.rows[0].cells[0].text != "Admission arm":
        continue
    table.autofit = False
    widths = [Mm(65), Mm(25), Mm(22), Mm(24), Mm(28)]
    for column, width in zip(table.columns, widths):
        column.width = width
    for index, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if index == 0:
            row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for cell, width in zip(row.cells, widths):
            cell.width = width
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.keep_with_next = index + 1 < len(table.rows)
doc.save(path)
PYTABLE
HOME="$tmp" soffice -env:UserInstallation="file://$tmp/lo" --headless \
  --convert-to pdf --outdir "$tmp" "$tmp/M-Memory.docx"
cp "$tmp/M-Memory.pdf" .
