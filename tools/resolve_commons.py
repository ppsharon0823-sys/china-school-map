#!/usr/bin/env python3
"""Commons 搜索生成器解析校园图（File空间, 1280px缩略图, 串行限速）"""
import json, subprocess, sys, urllib.parse, time

UA = "ChinaSchoolMap/1.0 (https://china-school-map.ppsharon.top; educational map; contact: admin@ppsharon.top)"
IP = "185.15.59.224"
SCHOOLS = json.load(open(sys.argv[1], encoding='utf-8'))

def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + params
    for attempt in range(4):
        r = subprocess.run(["curl","-s","-A",UA,"--connect-timeout","8","--max-time","30",
            "--resolve",f"commons.wikimedia.org:443:{IP}",url],capture_output=True,text=True,timeout=35)
        b = r.stdout.strip()
        if b and "too many requests" not in b.lower() and b.startswith("{"):
            return json.loads(b)
        time.sleep(12*(attempt+1))
    return {}

out = []
for i, it in enumerate(SCHOOLS):
    name = it["name"]
    got = None
    for q in [it.get("q"), it.get("q2")]:
        if got or not q: continue
        enc = urllib.parse.quote(q)
        data = api(f"action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=1&prop=imageinfo&iiprop=url&iiurlwidth=1280&gsrsearch={enc}")
        for p in data.get("query",{}).get("pages",{}).values():
            ii = p.get("imageinfo",[{}])[0]
            th = ii.get("thumburl") or ii.get("url")
            if th:
                th = th.split("?")[0]
                got = {"name":name,"url":th,"title":p.get("title","")}
        if not got: time.sleep(2.5)
    out.append(got or {"name":name,"url":None,"title":None})
    print(f"[{i+1}/{len(SCHOOLS)}] {name} -> {got['title'] if got else 'MISS'}", flush=True)
    time.sleep(2.5)

json.dump(out, open("/tmp/imgmap.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE", sum(1 for o in out if o["url"]), "/", len(SCHOOLS))
