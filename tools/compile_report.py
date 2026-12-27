import base64, json, os, urllib.request, urllib.error
root = r"C:\Users\24246\Downloads\project1-学生版\project3-blog\report"
tex = open(os.path.join(root, "main.tex"), encoding="utf-8").read()
resources = [{"main": True, "content": tex}]
figs = os.path.join(root, "figs")
for n in sorted(os.listdir(figs)):
    if n.endswith(".png") and not n.startswith("_"):
        b = open(os.path.join(figs, n), "rb").read()
        resources.append({"path": "figs/" + n, "file": base64.b64encode(b).decode()})
payload = {"compiler": "xelatex", "resources": resources}
data = json.dumps(payload).encode("utf-8")
print("payload", len(data), "resources", len(resources))
req = urllib.request.Request("https://latex.ytotech.com/builds/sync", data=data,
                             headers={"Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=300) as r:
        pdf = r.read()
        print("status", r.status, "pdf bytes", len(pdf))
        open(os.path.join(root, "main.pdf"), "wb").write(pdf)
except urllib.error.HTTPError as e:
    body = e.read().decode("utf-8", "replace")
    print("HTTP", e.code)
    print(body[:4000])
except Exception as e:
    print("ERR", repr(e))
