#!/usr/bin/env python3
"""Собрать zip для GitHub Releases + обновить latest.json.

Формат имени совместим со старым апдейтером: версия читается из имени архива.
Внутри — программа, assets, «Справочники» из Криптоскопа, примеры и инструкция.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT.parent
REPO_DEFAULT = "Pronz7/cryptoscop-xml-generator"
VERSION_DEFAULT = "1.000"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _add_tree(zf: zipfile.ZipFile, src: Path, arc_prefix: str) -> None:
    if not src.exists():
        return
    if src.is_file():
        zf.write(src, arc_prefix)
        return
    for path in sorted(src.rglob("*")):
        if path.is_file():
            zf.write(path, f"{arc_prefix}/{path.relative_to(src).as_posix()}")


def build(version: str, out_dir: Path, repo: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"Cryptoscop_XML_Generator_v.{version}.zip"
    archive_path = out_dir / archive_name

    handbooks = ROOT / "handbooks"
    if not handbooks.exists():
        raise SystemExit(f"Нет папки справочников: {handbooks}")

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        # Основной скрипт (при сборке exe сюда кладут XMLGenerator.exe)
        src_py = DESKTOP / "XMLGenerator_v2.0.0.py"
        if src_py.exists():
            zf.write(src_py, "XMLGenerator.py")
        fias = DESKTOP / "fias.py"
        if fias.exists():
            zf.write(fias, "fias.py")
        updater = DESKTOP / "updater.py"
        if updater.exists():
            zf.write(updater, "updater.py")

        _add_tree(zf, DESKTOP / "assets", "assets")
        _add_tree(zf, handbooks, "Справочники")
        _add_tree(zf, ROOT / "examples", "examples")
        _add_tree(zf, ROOT / "docs", "docs")
        _add_tree(zf, ROOT / "templates", "templates")

        readme = (
            "Криптоскоп XML Генератор Desktop v."
            f"{version}\n\n"
            "Справочники — из комплекта Криптоскопа (папка «Справочники»).\n"
            "Обновления публикуются в GitHub Releases:\n"
            f"https://github.com/{repo}/releases\n"
            "Поддержка: Telegram @CryptoscopSupport\n"
        )
        zf.writestr("README.txt", readme)

    digest = _sha256(archive_path)
    download_url = (
        f"https://github.com/{repo}/releases/download/"
        f"v{version}/{archive_name}"
    )
    updater_url = (
        f"https://github.com/{repo}/releases/latest/download/XMLGen_Updater.exe"
    )
    manifest = {
        "version": version,
        "archive_name": archive_name,
        "download_url": download_url,
        "updater_url": updater_url,
        "sha256": digest,
        "notes": "Desktop v." + version + " — справочники Криптоскопа в комплекте",
    }
    (out_dir / "latest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"archive: {archive_path}")
    print(f"sha256:  {digest}")
    print(f"manifest:{out_dir / 'latest.json'}")
    return archive_path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--version", default=VERSION_DEFAULT)
    p.add_argument("--out", type=Path, default=ROOT / "dist")
    p.add_argument("--repo", default=REPO_DEFAULT)
    args = p.parse_args()
    build(args.version, args.out, args.repo)


if __name__ == "__main__":
    main()
