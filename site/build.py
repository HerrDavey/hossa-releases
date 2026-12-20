"""Builds docs/index.html (the testers' page) from one template and the texts in two languages.

The page is written in Polish (search engines and visitors without JavaScript see it); the English texts ride along
as JSON and replace the Polish ones when English is picked (the PL / EN switch, ?lang=en, or a browser in English).
Run:  python site/build.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T: dict[str, dict[str, str]] = json.loads((ROOT / "texts.json").read_text(encoding="utf-8"))
page = (ROOT / "page.html").read_text(encoding="utf-8")


def fill(m: re.Match) -> str:
    key = m.group(1)
    if key not in T:
        raise KeyError(f"no text for {key!r}")
    return T[key]["pl"]


missing_en = [k for k, v in T.items() if not v.get("en")]
if missing_en:
    raise SystemExit(f"English missing for: {missing_en}")
html = re.sub(r"\{\{(\w+)\}\}", fill, page)
html = html.replace("__EN__", json.dumps({k: v["en"] for k, v in T.items()}, ensure_ascii=False))
html = html.replace("__PL__", json.dumps({k: v["pl"] for k, v in T.items()}, ensure_ascii=False))
(ROOT.parent / "docs" / "index.html").write_text(html, encoding="utf-8")
print(f"docs/index.html: {len(html) // 1024} KB, {len(T)} texts")
