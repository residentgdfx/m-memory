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
date: "Research proposal | Version 0.1 | 7 December 2026"
---
"""
Path(sys.argv[1], "manuscript.md").write_text(metadata + "\n## Abstract" + body)
PYDOC
pandoc --from=markdown --standalone --resource-path="$PWD" --reference-doc="$tmp/reference.docx" \
  "$tmp/manuscript.md" -o "$tmp/M-Memory.docx"
HOME="$tmp" soffice -env:UserInstallation="file://$tmp/lo" --headless \
  --convert-to pdf --outdir "$tmp" "$tmp/M-Memory.docx"
cp "$tmp/M-Memory.pdf" .
