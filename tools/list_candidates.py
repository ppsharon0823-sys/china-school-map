#!/usr/bin/env python3
"""列候选图（每校8个）供人工挑选"""
import json, subprocess, sys, urllib.parse, time
UA = "ChinaSchoolMap/1.0 (educational map; contact admin@ppsharon.top)"
IP = "185.15.59.224"
schools = json.load(open(sys.argv[1], encoding='utf-8'))
out = {}
for it in schools:
    enc = urllib.parse.quote(it["q"])
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=8&prop=imageinfo&iiprop=url&iiurlwidth=1280&gsrsearch={enc}"
    body = None
    for a in range(3):
        r = subprocess.run(["curl","-s","-A",UA,"--connect-timeout","8","--max-time","30","--resolve",f"commons.wikimedia.org:443:{IP}",url],capture_output=True,text=True,timeout=35)
        b = r.stdout.strip()
        if b.startswith("{"): body = b; break
        time.sleep(10)
    cands = []
    if body:
        data = json.loads(body)
        for p in sorted(data.get("query",{}).get("pages",{}).values(), key=lambda x:x.get("index",9)):
            ii = p.get("imageinfo",[{}])[0]
            th = (ii.get("thumburl") or ii.get("url") or "").split("?")[0]
            cands.append({"title":p.get("title",""),"url":th})
    out[it["name"]] = cands
    print("##", it["name"], flush=True)
    for c in cands: print("   ", c["title"], flush=True)
    time.sleep(3)
json.dump(out, open("/tmp/cands.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("SAVED /tmp/cands.json")
