"""Каталог Poly Haven (CC0) и загрузка выбранных моделей/HDRI в assets3d/.
assets3d/wanted.json: {"models":{"id":"1k"}, "hdris":{"id":"1k"}}"""
import json, os, urllib.request
D = os.path.join(os.path.dirname(__file__), "..", "assets3d"); os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "ImmerLex/1.0 (education app)"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
def js(u): return json.loads(get(u))
cat = {}
for t in ("models", "hdris"):
    a = js("https://api.polyhaven.com/assets?t=" + t)
    cat[t] = {k: {"name": v.get("name"), "cat": v.get("categories"), "tags": v.get("tags"), "poly": v.get("polycount"), "dim": v.get("dimensions")} for k, v in a.items()}
json.dump(cat, open(os.path.join(D, "catalog.json"), "w"), ensure_ascii=False, indent=0)
print("models", len(cat["models"]), "hdris", len(cat["hdris"]))
wp = os.path.join(D, "wanted.json")
want = json.load(open(wp)) if os.path.exists(wp) else {}
for k, res in want.get("models", {}).items():
    f = js("https://api.polyhaven.com/files/" + k)["gltf"][res]["gltf"]
    od = os.path.join(D, "models", k); os.makedirs(od, exist_ok=True)
    open(os.path.join(od, k + ".gltf"), "wb").write(get(f["url"]))
    n = 0
    for rel, inc in f.get("include", {}).items():
        p = os.path.join(od, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p): open(p, "wb").write(get(inc["url"])); n += 1
    print("model", k, res, "files", n + 1)
for k, res in want.get("hdris", {}).items():
    f = js("https://api.polyhaven.com/files/" + k)["hdri"][res]["hdr"]
    os.makedirs(os.path.join(D, "hdri"), exist_ok=True)
    open(os.path.join(D, "hdri", k + ".hdr"), "wb").write(get(f["url"])); print("hdri", k, res)
