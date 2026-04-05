#!/usr/bin/env python3
"""Export FastAPI OpenAPI schema to contracts/openapi.json (Phase B: API contract)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    # Ensure repo root on path when run as `python scripts/export_openapi.py`
    sys.path.insert(0, str(_REPO_ROOT / "src"))
    from team_cursor.app import app  # noqa: E402

    out = _REPO_ROOT / "contracts" / "openapi.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    schema = app.openapi()
    out.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
