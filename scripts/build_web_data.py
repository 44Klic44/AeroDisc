"""Упаковывает STL в assets/models-data.js (base64), чтобы index.html работал с file://."""

from __future__ import annotations

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
OUT = ROOT / "assets" / "models-data.js"


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def main() -> None:
    payload = {
        "version": "v4",
        "cover": b64(MODELS / "aerodisc_draft_v4.stl"),
        "nut": b64(MODELS / "aerodisc_nut_v4.stl"),
    }
    OUT.write_text(
        "// Сгенерировано scripts/build_web_data.py. Не редактировать вручную.\n"
        "window.AERODISC_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"WROTE {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
