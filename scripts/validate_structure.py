from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "hot_hoymiles_modbus"


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    sys.exit(1)


manifest_path = ROOT / "custom_components" / DOMAIN / "manifest.json"
if not manifest_path.exists():
    fail(f"Missing manifest: {manifest_path}")

try:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
except json.JSONDecodeError as exc:
    fail(f"Invalid manifest JSON: {exc}")

required_keys = {
    "domain",
    "name",
    "documentation",
    "issue_tracker",
    "codeowners",
    "version",
}

missing = required_keys - set(manifest.keys())
if missing:
    fail(f"Manifest is missing required keys: {sorted(missing)}")

if manifest.get("domain") != DOMAIN:
    fail(f"Manifest domain must be '{DOMAIN}', got '{manifest.get('domain')}'")

hacs_path = ROOT / "hacs.json"
if not hacs_path.exists():
    fail("Missing hacs.json in repository root")

try:
    hacs = json.loads(hacs_path.read_text(encoding="utf-8"))
except json.JSONDecodeError as exc:
    fail(f"Invalid hacs.json: {exc}")

if "name" not in hacs:
    fail("hacs.json must include a name")

strings_path = ROOT / "custom_components" / DOMAIN / "strings.json"
if not strings_path.exists():
    fail("Missing strings.json for config flow translations")

print("Structure checks passed")
