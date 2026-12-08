"""Write the API's OpenAPI document to apps/web/openapi.json (input for the web app's generated types).

Usage: .venv/Scripts/python scripts/export_openapi.py   (then `npm run gen:api` in apps/web)
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

API_ROOT = Path(__file__).resolve().parents[1]
OUT = API_ROOT.parents[1] / "apps" / "web" / "openapi.json"

os.chdir(API_ROOT)
sys.path.insert(0, str(API_ROOT))
os.environ.setdefault("FV_DATABASE_URL", "postgresql+psycopg://unused@localhost/unused")  # no connection is made

from framevault.main import create_app  # noqa: E402

OUT.write_text(json.dumps(create_app().openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {OUT}")
