#!/usr/bin/env python3
"""Validates every theme in themes/ and writes the repository to dist/.

    python tools/build_index.py          # check + build dist/index.json
    python tools/build_index.py --check  # check only

The rules match the app's own check (crates/core/src/themes.rs in
TRMNL/NoctraReader), so a theme that passes here installs in the app.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES = ROOT / "themes"
DIST = ROOT / "dist"

COLOR_ROLES = {
    "primary", "on_primary", "primary_container", "on_primary_container",
    "secondary", "on_secondary", "secondary_container", "on_secondary_container",
    "tertiary", "on_tertiary",
    "background", "on_background", "surface", "on_surface",
    "surface_variant", "on_surface_variant",
    "surface_container_lowest", "surface_container_low", "surface_container",
    "surface_container_high", "surface_container_highest",
    "outline", "outline_variant", "error", "on_error",
}
REQUIRED_ROLES = ("primary", "background")
FIELDS = {"id", "name", "author", "version", "description", "corner_radius", "layout", "dark", "light"}
LAYOUTS = {"library": ("classic", "spotlight"), "details": ("classic", "banner")}
ID = re.compile(r"^[a-z0-9-]{1,40}$")
VERSION = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")
HEX = re.compile(r"^#([0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def check(path: Path) -> list[str]:
    try:
        theme = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"not valid JSON: {e}"]
    if not isinstance(theme, dict):
        return ["the file must be a JSON object"]
    errors = [f'unknown field "{k}"' for k in theme if k not in FIELDS]
    for field in ("id", "name", "version"):
        if not isinstance(theme.get(field), str):
            errors.append(f'"{field}" is required')
    if errors:
        return errors
    if not ID.match(theme["id"]):
        errors.append(f'id "{theme["id"]}" must be 1-40 lowercase letters, digits or dashes')
    if path.stem != theme["id"]:
        errors.append(f'the file must be named {theme["id"]}.json')
    if not theme["name"].strip() or len(theme["name"]) > 40:
        errors.append("name must be 1-40 characters")
    if not VERSION.match(theme["version"]):
        errors.append(f'version "{theme["version"]}" is not semantic (e.g. 1.0.0)')
    layout = theme.get("layout", {})
    if not isinstance(layout, dict):
        errors.append('layout must be an object, e.g. {"library": "spotlight"}')
    else:
        for key, value in layout.items():
            if key not in LAYOUTS:
                errors.append(f'unknown layout "{key}" (use "library" or "details")')
            elif value not in LAYOUTS[key]:
                errors.append(f'layout.{key} must be "{LAYOUTS[key][0]}" or "{LAYOUTS[key][1]}"')
    radius = theme.get("corner_radius")
    if radius is not None and (not isinstance(radius, int) or not 0 <= radius <= 32):
        errors.append("corner_radius must be a whole number from 0 to 32")
    if "dark" not in theme and "light" not in theme:
        errors.append('a theme needs a "dark" or a "light" palette (or both)')
    for mode in ("dark", "light"):
        palette = theme.get(mode)
        if palette is None:
            continue
        if not isinstance(palette, dict):
            errors.append(f'"{mode}" must be an object of colors')
            continue
        errors += [f'the {mode} palette needs "{r}"' for r in REQUIRED_ROLES if r not in palette]
        for role, color in palette.items():
            if role not in COLOR_ROLES:
                errors.append(f'unknown color "{role}" in the {mode} palette')
            elif not isinstance(color, str) or not HEX.match(color):
                errors.append(f"{mode}.{role} is {color!r}, expected #RRGGBB or #AARRGGBB")
    return errors


def preview(theme: dict) -> list[str]:
    palette = theme.get("dark") or theme.get("light")
    return [palette[r] for r in ("primary", "background", "surface_container") if r in palette]


def main() -> int:
    check_only = "--check" in sys.argv
    files = sorted(THEMES.glob("*.json"))
    failed = False
    ids = set()
    entries = []
    for path in files:
        errors = check(path)
        if not errors:
            theme = json.loads(path.read_text(encoding="utf-8"))
            if theme["id"] in ids:
                errors.append(f'id "{theme["id"]}" is used twice')
            ids.add(theme["id"])
        if errors:
            failed = True
            for e in errors:
                print(f"::error file=themes/{path.name}::{path.name}: {e}")
            continue
        entries.append({
            "id": theme["id"],
            "name": theme["name"],
            "author": theme.get("author", ""),
            "description": theme.get("description", ""),
            "version": theme["version"],
            "file": f"themes/{path.name}",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "preview": preview(theme),
        })
        print(f"ok  {path.name}")
    if failed:
        return 1
    if check_only:
        return 0
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "themes").mkdir(parents=True)
    for path in files:
        shutil.copyfile(path, DIST / "themes" / path.name)
    index = {"name": "Noctra themes", "themes": sorted(entries, key=lambda e: e["name"].lower())}
    (DIST / "index.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    print(f"built dist/ with {len(entries)} themes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
