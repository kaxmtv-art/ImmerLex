"""Каталог Poly Haven (CC0) и загрузка выбранных моделей, HDRI и текстур в assets3d/.
assets3d/wanted.json: {"models":{"id":"1k"}, "hdris":{"id":"1k"}, "textures":{"id":"1k"}, "extra":{"path":"url"}}"""
import json, os, urllib.request
D = os.path.join(os.path.dirname(__file__), "..", "assets3d"); os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "ImmerLex/1.0 (education app)"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
def js(u): return json.loads(get(u))
def save(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(data)
cat = {}
for t in ("models", "hdris", "textures"):
    a = js("https://api.polyhaven.com/assets?t=" + t)
    cat[t] = {k: {"name": v.get("name"), "cat": v.get("categories"), "tags": v.get("tags"), "poly": v.get("polycount"), "dim": v.get("dimensions")} for k, v in a.items()}
json.dump(cat, open(os.path.join(D, "catalog.json"), "w"), ensure_ascii=False, indent=0)
print({k: len(v) for k, v in cat.items()})
wp = os.path.join(D, "wanted.json")
want = json.load(open(wp)) if os.path.exists(wp) else {}
for k, res in want.get("models", {}).items():
    try:
        f = js("https://api.polyhaven.com/files/" + k)["gltf"][res]["gltf"]
        od = os.path.join(D, "models", k)
        if not os.path.exists(os.path.join(od, k + ".gltf")):
            save(os.path.join(od, k + ".gltf"), get(f["url"]))
            for rel, inc in f.get("include", {}).items(): save(os.path.join(od, rel), get(inc["url"]))
        print("model", k, "ok")
    except Exception as e: print("model", k, "FAIL", e)
for k, res in want.get("hdris", {}).items():
    try:
        p = os.path.join(D, "hdri", k + "_" + res + ".hdr")
        if not os.path.exists(p): save(p, get(js("https://api.polyhaven.com/files/" + k)["hdri"][res]["hdr"]["url"]))
        print("hdri", k, "ok")
    except Exception as e: print("hdri", k, "FAIL", e)
for k, res in want.get("textures", {}).items():
    try:
        f = js("https://api.polyhaven.com/files/" + k)
        for m, n in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
            if m in f:
                p = os.path.join(D, "tex", k, n + ".jpg")
                if not os.path.exists(p): save(p, get(f[m][res]["jpg"]["url"]))
        print("tex", k, "ok")
    except Exception as e: print("tex", k, "FAIL", e)
for rel, url in want.get("extra", {}).items():
    try:
        p = os.path.join(D, rel)
        if not os.path.exists(p): save(p, get(url))
        print("extra", rel, "ok")
    except Exception as e: print("extra", rel, "FAIL", e)

for rel, base in want.get("tfjs", {}).items():
    try:
        mj = get(base + "model.json"); save(os.path.join(D, rel, "model.json"), mj)
        for grp in json.loads(mj).get("weightsManifest", []):
            for pth in grp["paths"]:
                p = os.path.join(D, rel, pth)
                if not os.path.exists(p): save(p, get(base + pth))
        print("tfjs", rel, "ok")
    except Exception as e: print("tfjs", rel, "FAIL", e)
