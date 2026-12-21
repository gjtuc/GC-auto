# -*- coding: utf-8
"""Find Excel (DDE) paste-links saved inside an Origin project (.opju).

On 2026-12-22 a cell range in one book was a DDE paste-link to an Excel file on
G:. Every time the project opened, Origin tried to reach Excel: it asked
"Remote data is not accessible. Start application Excel?" and hung for 30 s to
4 min. New experiment folders copy the newest folder as a template, so the link
spread to every later opju.

The link is stored as plain text in the opju, e.g.::

    [R2C10:R130C10] [G:\\...\\[name.xlsx]Sheet1] [Excel]

Fix in Origin (reversible, values stay): right-click a worksheet cell →
Remove Links... → Remove Links in: Project, tick only "Excel(DDE) Links" → OK,
then save. See docs/ORIGIN_GUI_위탁.md §9-3.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from typing import List

_DDE = re.compile(
    rb"\[(R\d+C\d+(?::R\d+C\d+)?)\] "
    rb"\[([^\[\]\x00\r\n]*\[[^\[\]\x00\r\n]+\][^\[\]\x00\r\n]*)\] "
    rb"\[Excel\]"
)


@dataclass(frozen=True)
class ExcelLink:
    cells: str
    source: str

    def __str__(self) -> str:
        return f"{self.cells} ← {self.source}"


def _decode(raw: bytes) -> str:
    for enc in ("utf-8", "cp949"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1")


def find_excel_links_in_bytes(data: bytes) -> List[ExcelLink]:
    return [ExcelLink(_decode(m.group(1)), _decode(m.group(2))) for m in _DDE.finditer(data)]


def find_excel_links(path: str) -> List[ExcelLink]:
    """Excel DDE links saved in ``path`` (empty list if none)."""
    with open(path, "rb") as fh:
        return find_excel_links_in_bytes(fh.read())


def warn_excel_links(path: str, *, out=None) -> List[ExcelLink]:
    """Print a warning for each Excel DDE link in ``path``; return the links.

    Never raises on read errors: the opju may be open in Origin or G: may be
    gone. Those cases print nothing and return an empty list.
    """
    out = out or sys.stdout
    try:
        links = find_excel_links(path)
    except OSError:
        return []
    for link in links:
        print(
            f"  [경고] opju에 Excel 연결(DDE)이 있음: {link} — 열 때 Excel 확인 창·지연. "
            "Origin에서 Remove Links(Excel(DDE) Links만)로 끊을 것 (docs/ORIGIN_GUI_위탁.md §9-3)",
            file=out,
        )
    return links


if __name__ == "__main__":  # python -m data_pc_origin.opju_links <opju> ...
    found = 0
    for p in sys.argv[1:]:
        links = find_excel_links(p)
        found += len(links)
        print(f"{p}: {len(links)}")
        for link in links:
            print(f"  {link}")
    sys.exit(1 if found else 0)
