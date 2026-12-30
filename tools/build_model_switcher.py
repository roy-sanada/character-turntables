#!/usr/bin/env python3
"""Build a character page with a model switcher from packed turntable pages.

Usage:
  python3 tools/build_model_switcher.py --output-dir mature --default doubao \
      --model doubao=豆包版=/path/to/doubao.html \
      --model muse=Muse版=/path/to/muse.html

Each packed page's embedded frames are split into frames-<key>.js beside a
small index.html. Only the selected model's frame file is loaded, so visitors
do not download both sets up front; switching loads the other set once and
keeps the current angle, zoom and vertical pan. The default model's page
provides the layout and controls (rotate, vertical pan, zoom, reset).
Only the Python standard library is used.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FRAMES_RE = re.compile(r"const FRAMES = (\[.*?\]);", re.S)

SWITCHER_CSS = """
  .model-switch { display: flex; gap: 6px; }
  .model-switch button.active {
    background: #8a7a5c; border-color: #8a7a5c; color: #fff;
  }
"""

LOAD_JS = """
// --- model switcher: frame sets live in frames-<key>.js, loaded on demand ---
const MODEL_LABELS = __LABELS__;
function setLoading(text) {
  let el = document.getElementById('loading');
  if (!el) {
    el = document.createElement('div');
    el.id = 'loading';
    document.getElementById('stage').appendChild(el);
  }
  el.textContent = text;
  el.style.display = text ? 'flex' : 'none';
}
function applyFrames(key) {
  FRAMES = FRAME_SETS[key];
  COUNT = FRAMES.length;
  images = []; loaded = 0;
  setLoading('正在载入 ' + MODEL_LABELS[key] + ' ' + COUNT + ' 帧…');
  FRAMES.forEach((src, i) => {
    const img = new Image();
    img.onload = () => {
      loaded++;
      if (i === frameIndex()) draw();
      if (loaded === COUNT) { setLoading(''); draw(); }
    };
    img.src = src;
    images[i] = img;
  });
  draw();
}
function loadModel(key) {
  if (key === currentModel) return;
  currentModel = key;
  document.querySelectorAll('.model-switch button').forEach(b => {
    b.classList.toggle('active', b.dataset.model === key);
  });
  if (FRAME_SETS[key]) { applyFrames(key); return; }
  setLoading('正在载入 ' + MODEL_LABELS[key] + '…');
  const script = document.createElement('script');
  script.src = 'frames-' + key + '.js';
  script.onload = () => { if (currentModel === key) applyFrames(key); };
  script.onerror = () => setLoading(MODEL_LABELS[key] + '载入失败，请刷新重试');
  document.head.appendChild(script);
}
document.querySelectorAll('.model-switch button').forEach(b => {
  b.addEventListener('click', () => loadModel(b.dataset.model));
});
loadModel('__DEFAULT__');
"""

OLD_LOAD_BLOCK = """FRAMES.forEach((src, i) => {
  const img = new Image();
  img.onload = () => {
    loaded++;
    if (i === 0) draw();
    if (loaded === COUNT) {
      document.getElementById('loading').remove();
      draw();
    }
  };
  img.src = src;
  images[i] = img;
});"""


def extract_frames(path):
    match = FRAMES_RE.search(path.read_text(encoding="utf-8"))
    if not match:
        sys.exit(f"{path} 里找不到内嵌帧（const FRAMES）")
    return json.loads(match.group(1))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output-dir", required=True, help="角色目录，如 mature")
    ap.add_argument("--default", required=True, help="默认显示的模型 key")
    ap.add_argument("--model", action="append", required=True,
                    help="key=显示名=打包好的转台 HTML，可重复")
    args = ap.parse_args()

    models = []
    for spec in args.model:
        key, label, path = spec.split("=", 2)
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", key):
            sys.exit(f"模型 key 只能用小写英文、数字和连字符：{key!r}")
        models.append((key, label, Path(path)))
    keys = [k for k, _, _ in models]
    if args.default not in keys:
        sys.exit(f"--default {args.default} 不在模型列表 {keys} 里")

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    for key, label, path in models:
        frames = extract_frames(path)
        counts[key] = len(frames)
        js = (f"window.TURNTABLE_FRAMES_{key.upper()} = "
              f"{json.dumps(frames)};\n"
              f"FRAME_SETS[{json.dumps(key)}] = "
              f"window.TURNTABLE_FRAMES_{key.upper()};\n")
        (out / f"frames-{key}.js").write_text(js, encoding="utf-8")
        print(f"{label}：{len(frames)} 帧 -> {out}/frames-{key}.js "
              f"（{(out / f'frames-{key}.js').stat().st_size / 1048576:.1f} MiB）")
    if len(set(counts.values())) != 1:
        sys.exit(f"各模型帧数不一致：{counts}")

    default_path = dict((k, p) for k, _, p in models)[args.default]
    page = default_path.read_text(encoding="utf-8")
    page, n = FRAMES_RE.subn(
        "let FRAMES = [];\nconst FRAME_SETS = {};\nlet currentModel = null;",
        page, count=1)
    assert n == 1
    page = page.replace("const COUNT = FRAMES.length;",
                        f"let COUNT = {counts[args.default]};", 1)
    assert OLD_LOAD_BLOCK in page, "找不到原始载入代码，打包器模板可能变了"
    labels = {k: label for k, label, _ in models}
    load_js = (LOAD_JS.replace("__LABELS__", json.dumps(labels, ensure_ascii=False))
               .replace("__DEFAULT__", args.default))
    page = page.replace(OLD_LOAD_BLOCK, load_js.strip(), 1)

    buttons = "".join(
        f'<button type="button" data-model="{key}"'
        f'{" class=\"active\"" if key == args.default else ""}>{label}</button>'
        for key, label, _ in models)
    page = page.replace(
        '<button id="bgBtn"',
        f'<div class="model-switch">{buttons}</div>\n  <button id="bgBtn"', 1)
    page = page.replace("</style>", SWITCHER_CSS + "</style>", 1)
    if "data-showcase-home" not in page:
        home = ('<a data-showcase-home href="../" style="position:fixed;left:16px;top:54px;'
                "z-index:10;font-size:13px;padding:6px 14px;border-radius:999px;"
                "border:1px solid rgba(128,120,105,.45);background:rgba(255,255,255,.35);"
                'color:inherit;text-decoration:none;backdrop-filter:blur(4px)">← 全部角色</a>')
        page = page.replace("</body>", home + "\n</body>", 1)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"完成：{out}/index.html（{(out / 'index.html').stat().st_size / 1024:.0f} KiB），"
          f"默认 {labels[args.default]}，共 {len(models)} 个模型可切换")


if __name__ == "__main__":
    main()
