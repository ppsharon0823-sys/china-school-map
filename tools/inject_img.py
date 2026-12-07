#!/usr/bin/env python3
"""把 IMG 映射注入 index.html（幂等）+ CSS + 弹窗主图"""
import json, re, sys

MAPDIR = "/root/.openclaw/workspace/china-school-map"
src = open(f"{MAPDIR}/index.html", encoding="utf-8").read()

# 幂等：先移除旧 IMG 块
src = re.sub(r'\nconst IMG = \{.*?\};\n', '\n', src, flags=re.S)

imgfiles = json.load(open("/tmp/imgfiles.json", encoding='utf-8'))
lines = []
for k, v in sorted(imgfiles.items()):
    lines.append(f'"{k}":"{v}"')
img_js = "const IMG = {\n  " + ",\n  ".join(lines) + "\n};"

anchor = "const RANK = {"
assert anchor in src
src = src.replace(anchor, img_js + "\n\n" + anchor, 1)

# 弹窗：排名行之后插入主图
old = "${rkHtml}\n    <div class=\"row\"><b>地区：</b>${d.city}</div>"
new = "${rkHtml}\n    ${IMG && IMG[d.name] ? `<img class=\"mainimg\" src=\"${IMG[d.name]}\" alt=\"${d.name}\" loading=\"lazy\" onerror=\"this.remove()\">` : ''}\n    <div class=\"row\"><b>地区：</b>${d.city}</div>"
assert old in src, "popup anchor missing"
src = src.replace(old, new)

# CSS
css_anchor = ".rank{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin:-2px 0 6px}"
assert css_anchor in src
src = src.replace(css_anchor, css_anchor + "\n.pop img.mainimg{width:100%;border-radius:10px;margin:2px 0 8px;display:block;box-shadow:0 2px 10px rgba(0,0,0,.35)}")

open(f"{MAPDIR}/index.html","w",encoding="utf-8").write(src)
print(f"injected {len(imgfiles)} images into index.html")
