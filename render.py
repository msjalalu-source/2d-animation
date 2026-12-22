import base64, json, pathlib, subprocess, urllib.request
from playwright.sync_api import sync_playwright

def ayah(n):
    url = f"https://api.alquran.cloud/v1/ayah/{n}/quran-simple"
    return json.load(urllib.request.urlopen(url, timeout=60))["data"]["text"]

a = ayah("8:33")
parts = a.split("ۚ") if "ۚ" in a else [a, a]
q = {"a1": parts[0].strip(), "a2": parts[-1].strip(), "a3": ayah("29:32")}
ff = subprocess.Popen("ffmpeg -y -f image2pipe -framerate 24 -i - -c:v libx264 -pix_fmt yuv420p /tmp/video.mp4".split(), stdin=subprocess.PIPE)
with sync_playwright() as p:
    page = p.chromium.launch().new_page()
    page.goto(pathlib.Path("scene.html").resolve().as_uri())
    page.evaluate("Promise.all(['40px Amiri','30px \"Noto Sans Bengali\"'].map(f=>document.fonts.load(f,'ا অ')))")
    for i in range(120 * 24):
        url = page.evaluate("([t,q])=>draw(t,q)", [i / 24, q])
        ff.stdin.write(base64.b64decode(url.split(",")[1]))
ff.stdin.close()
assert ff.wait() == 0
