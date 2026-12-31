#!/usr/bin/env python3
"""Add (or update) a character in this showcase repo and rebuild the gallery.

Usage:
  python3 tools/add_character.py --slug vice --name-zh 薇思 --name-en Vice \
      --html /path/to/薇思360转台.html --preview /path/to/preview.webp
  python3 tools/add_character.py --rebuild        # only regenerate index.html

Each character lives in <slug>/index.html with <slug>/preview.<ext> beside it.
characters.json is the manifest; the gallery index.html is generated from it,
so adding a character never means hand-editing the homepage.
Only the Python standard library is used.
"""
import argparse
import base64
import html as html_lib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "characters.json"

HOME_LINK = (
    '<a data-showcase-home href="../" style="position:fixed;left:16px;top:54px;'
    "z-index:10;font-size:13px;padding:6px 14px;border-radius:999px;"
    "border:1px solid rgba(128,120,105,.45);background:rgba(255,255,255,.35);"
    'color:inherit;text-decoration:none;backdrop-filter:blur(4px)">← 全部角色</a>'
)

GALLERY = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>角色 360° 转台 · Character Turntables</title>
<style>
  * { box-sizing: border-box; margin: 0; }
  body {
    font-family: system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: radial-gradient(120% 90% at 50% 0%, #3a3a40 0%, #232328 60%, #17171b 100%);
    color: #ece9e2; min-height: 100vh; padding: 40px 20px 56px;
  }
  header { text-align: center; margin-bottom: 36px; }
  h1 { font-size: 28px; font-weight: 600; letter-spacing: .06em; }
  header p { opacity: .65; margin-top: 10px; font-size: 14px; }
  .grid {
    display: grid; gap: 22px; max-width: 1080px; margin: 0 auto;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  }
  .card {
    display: block; text-decoration: none; color: inherit; border-radius: 16px;
    overflow: hidden; background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.10);
    transition: transform .18s ease, border-color .18s ease;
  }
  .card:hover { transform: translateY(-3px); border-color: rgba(255,255,255,.28); }
  .card img { display: block; width: 100%; aspect-ratio: 16 / 7; object-fit: cover; }
  .card .body { padding: 16px 18px 18px; display: flex; align-items: baseline; gap: 10px; }
  .card .name { font-size: 20px; font-weight: 600; }
  .card .en { opacity: .6; font-size: 14px; letter-spacing: .04em; }
  .card .go { margin-left: auto; opacity: .75; font-size: 13px; white-space: nowrap; }
  footer { text-align: center; opacity: .5; font-size: 13px; margin-top: 40px; }
</style>
</head>
<body>
<header>
  <h1>角色 360° 转台</h1>
  <p>点任意角色进入转台 · 左右拖动旋转 · 上下拖动看头脚 · 滚轮 / 双指缩放</p>
</header>
<main class="grid">
__CARDS__
</main>
<footer>Character Turntables · 共 __COUNT__ 位角色 · <a href="https://ko-fi.com/roysanada" style="color:inherit">☕ 支持这个项目</a></footer>
</body>
</html>
"""

CARD = """  <a class="card" href="{slug}/">
    <img src="{preview}" alt="{name_zh} {name_en} 八视角预览" loading="lazy">
    <div class="body"><span class="name">{name_zh}</span><span class="en">{name_en}</span><span class="go">进入转台 →</span></div>
  </a>"""


def load_manifest():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return []


PREVIEW_MIME = {".webp": "image/webp", ".png": "image/png",
                ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


def preview_uri(character):
    """Embed the preview in the gallery so the repo stays text-only and
    pushes in one snapshot (no binary files)."""
    path = ROOT / character["slug"] / character["preview"]
    mime = PREVIEW_MIME.get(path.suffix.lower(), "image/webp")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def rebuild_gallery(characters):
    cards = "\n".join(
        CARD.format(
            slug=c["slug"],
            preview=preview_uri(c),
            name_zh=html_lib.escape(c["name_zh"]),
            name_en=html_lib.escape(c["name_en"]),
        )
        for c in characters
    )
    page = GALLERY.replace("__CARDS__", cards).replace("__COUNT__", str(len(characters)))
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    (ROOT / ".nojekyll").touch()


def add_character(args):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.slug):
        sys.exit(f"slug 只能用小写英文、数字和连字符：{args.slug!r}")
    html_src, preview_src = Path(args.html), Path(args.preview)
    for p in (html_src, preview_src):
        if not p.is_file():
            sys.exit(f"文件不存在：{p}")
    dest = ROOT / args.slug
    dest.mkdir(parents=True, exist_ok=True)

    page = html_src.read_text(encoding="utf-8")
    if "data-showcase-home" not in page:
        page = page.replace("</body>", HOME_LINK + "\n</body>", 1)
    (dest / "index.html").write_text(page, encoding="utf-8")

    preview_name = "preview" + preview_src.suffix.lower()
    for old in dest.glob("preview.*"):
        if old.name != preview_name:
            old.unlink()
    if preview_src.resolve() != (dest / preview_name).resolve():
        shutil.copyfile(preview_src, dest / preview_name)

    characters = load_manifest()
    entry = {
        "slug": args.slug,
        "name_zh": args.name_zh,
        "name_en": args.name_en,
        "preview": preview_name,
    }
    for i, c in enumerate(characters):
        if c["slug"] == args.slug:
            characters[i] = entry
            break
    else:
        characters.append(entry)
    MANIFEST.write_text(
        json.dumps(characters, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    rebuild_gallery(characters)
    size = (dest / "index.html").stat().st_size / 1048576
    print(f"完成：{args.name_zh} {args.name_en} -> {args.slug}/index.html（{size:.1f} MiB），"
          f"展厅共 {len(characters)} 位角色")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slug", help="网址用的小写英文名，如 vice / mature")
    ap.add_argument("--name-zh", help="中文名，如 薇思")
    ap.add_argument("--name-en", help="英文名，如 Vice")
    ap.add_argument("--html", help="打包好的单文件转台 HTML")
    ap.add_argument("--preview", help="八视角预览图（webp/png/jpg）")
    ap.add_argument("--rebuild", action="store_true", help="只按 characters.json 重建首页")
    args = ap.parse_args()
    if args.rebuild:
        characters = load_manifest()
        rebuild_gallery(characters)
        print(f"首页已重建，共 {len(characters)} 位角色")
        return
    missing = [k for k in ("slug", "name_zh", "name_en", "html", "preview")
               if not getattr(args, k)]
    if missing:
        ap.error("缺少参数：" + ", ".join("--" + m.replace("_", "-") for m in missing))
    add_character(args)


if __name__ == "__main__":
    main()
