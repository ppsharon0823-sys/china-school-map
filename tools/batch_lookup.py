#!/usr/bin/env python3
"""批量 imageinfo 查询：File标题列表 -> 1280px thumburl"""
import json, subprocess, sys, urllib.parse, time

UA = "ChinaSchoolMap/1.0 (educational map; contact admin@ppsharon.top)"
IP = "185.15.59.224"
sel = json.load(open(sys.argv[1], encoding='utf-8'))
titles = list(sel.values())
result = {}
B = 20
for i in range(0, len(titles), B):
    batch = titles[i:i+B]
    t = urllib.parse.quote("|".join(batch))
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url&iiurlwidth=1280&titles={t}"
    body = None
    for a in range(4):
        r = subprocess.run(["curl","-s","-A",UA,"--connect-timeout","8","--max-time","40",
            "--resolve",f"commons.wikimedia.org:443:{IP}",url],capture_output=True,text=True,timeout=45)
        b = r.stdout.strip()
        if b.startswith("{"): body = b; break
        time.sleep(12*(a+1))
    if not body:
        print("batch fail", i); continue
    data = json.loads(body)
    for p in data.get("query",{}).get("pages",{}).values():
        title = p.get("title","")
        ii = p.get("imageinfo",[{}])[0]
        th = (ii.get("thumburl") or ii.get("url") or "").split("?")[0]
        result[title] = th
    time.sleep(3)
inv = {v:k for k,v in sel.items()}
out = []
for name, title in sel.items():
    out.append({"name":name, "url":result.get(title), "title":title})
json.dump(out, open("/tmp/imgmap.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
for o in out:
    print("OK " if o["url"] else "MISS", o["name"], "<-", o["title"], flush=True)
print("DONE", sum(1 for o in out if o["url"]), "/", len(out))
