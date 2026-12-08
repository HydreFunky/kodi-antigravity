#!/usr/bin/env python3
"""
Automated Kodi Repository Builder for GitHub (Netiwork/kodi-antigravity)
- Validates all XML files in skin.antigravity/ and repository.antigravity/
- Packages zip archives into repo/<addon_id>/<addon_id>-<version>.zip
- Generates repo/addons.xml and repo/addons.xml.md5
- Generates root index.html + copies repository zip at root for Kodi File Manager
"""

import hashlib
import os
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_DIR = ROOT / "repo"
ADDON_DIRS = [
    ROOT / "repository.antigravity",
    ROOT / "skin.antigravity",
]


def get_addon_meta(addon_dir: Path):
    addon_xml = addon_dir / "addon.xml"
    tree = ET.parse(addon_xml)
    root = tree.getroot()
    return root.attrib["id"], root.attrib["version"], addon_xml.read_text(encoding="utf-8")


def validate_all_xml():
    count = 0
    for addon_dir in ADDON_DIRS:
        for xml_file in sorted(addon_dir.rglob("*.xml")):
            try:
                ET.parse(xml_file)
                count += 1
            except ET.ParseError as exc:
                sys.exit(f"[XML ERROR] {xml_file}: {exc}")
    print(f"[XML] Validated {count} XML files with 0 errors.")


def zip_addon(addon_dir: Path, addon_id: str, version: str) -> Path:
    out_dir = REPO_DIR / addon_id
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{addon_id}-{version}.zip"
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for dirpath, _, filenames in os.walk(addon_dir):
            for fname in sorted(filenames):
                full_path = Path(dirpath) / fname
                arcname = Path(addon_id) / full_path.relative_to(addon_dir)
                zf.write(full_path, arcname)

    # Copy icon/fanart next to zip so Kodi displays artwork in Repository browser
    for rel in ("icon.png", "resources/icon.png", "resources/fanart.jpg"):
        src = addon_dir / rel
        if src.exists():
            dst = out_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    print(f"[ZIP] {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size / 1024:.1f} KB)")
    return zip_path


def build_addons_xml(addon_xml_snippets: list[str]):
    lines = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', "<addons>"]
    for snippet in addon_xml_snippets:
        cleaned = "\n".join(
            line for line in snippet.splitlines()
            if not line.strip().startswith("<?xml")
        ).strip()
        lines.append(cleaned)
    lines.append("</addons>\n")
    content = "\n".join(lines)

    addons_xml_path = REPO_DIR / "addons.xml"
    addons_xml_path.write_text(content, encoding="utf-8")
    # Validate generated addons.xml
    ET.parse(addons_xml_path)

    md5 = hashlib.md5(content.encode("utf-8")).hexdigest()
    (REPO_DIR / "addons.xml.md5").write_text(md5, encoding="utf-8")
    print(f"[REPO] Generated repo/addons.xml & repo/addons.xml.md5 ({md5})")


def build_index_html(repo_zip_name: str):
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>Antigravity Kodi Repository</title>
</head>
<body>
  <h1>Antigravity Kodi Repository</h1>
  <ul>
    <li><a href="{repo_zip_name}">{repo_zip_name}</a></li>
  </ul>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"[WEB] Generated index.html -> {repo_zip_name}")


def main():
    REPO_DIR.mkdir(parents=True, exist_ok=True)
    validate_all_xml()

    snippets = []
    repo_zip_name = None

    for addon_dir in ADDON_DIRS:
        addon_id, version, xml_text = get_addon_meta(addon_dir)
        zip_path = zip_addon(addon_dir, addon_id, version)
        snippets.append(xml_text)
        if addon_id == "repository.antigravity":
            repo_zip_name = zip_path.name
            shutil.copy2(zip_path, ROOT / repo_zip_name)

    build_addons_xml(snippets)
    if repo_zip_name:
        build_index_html(repo_zip_name)

    print("[DONE] Repository build complete and ready to push to GitHub.")


if __name__ == "__main__":
    main()
