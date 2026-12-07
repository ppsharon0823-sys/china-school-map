#!/usr/bin/env python3
"""通过 weserv 代理下载学校主图（快且稳）"""
import json, subprocess, sys, os, time, concurrent.futures

items = json.load(open(sys.argv[1], encoding='utf-8'))  # [{name,url}]
MAPDIR = "/root/.openclaw/workspace/china-school-map"
outdir = os.path.join(MAPDIR, "img"); os.makedirs(outdir, exist_ok=True)

def slug(i): return f"u{i:03d}.jpg"

def valid(p):
    try:
        h = open(p,'rb').read(3)
        return h[:2]==b'\xff\xd8' or h[:3]==b'\x89PN'
    except Exception: return False

def dl(arg):
    i, it = arg
    if not it.get("url"): return (it["name"], None, "nourl")
    path = os.path.join(outdir, slug(i))
    if os.path.exists(path) and os.path.getsize(path)>15000 and valid(path):
        return (it["name"], f"img/{slug(i)}", "cached")
    wurl = "https://images.weserv.nl/?url=" + it["url"].replace("https://","") + "&w=1280&output=jpg&q=82"
    for att in range(3):
        subprocess.run(["curl","-sL","--connect-timeout","10","--max-time","120","-o",path,wurl],timeout=130)
        if os.path.exists(path) and os.path.getsize(path)>15000 and valid(path):
            return (it["name"], f"img/{slug(i)}", "ok")
        time.sleep(3*(att+1))
    return (it["name"], None, "fail")

result = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    for name, rel, st in ex.map(dl, list(enumerate(items))):
        if rel: result[name] = rel
        print(f"{st:7s} {name}", flush=True)
json.dump(result, open("/tmp/imgfiles.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"DONE {len(result)}/{len(items)}")
