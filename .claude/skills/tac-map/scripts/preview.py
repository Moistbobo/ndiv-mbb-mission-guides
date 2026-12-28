"""python preview.py OUTDIR PAGE [PAGE ...]: screenshots every <svg viewBox> map, 1000 px wide."""
import os, pathlib, re, shutil, subprocess, sys

out = pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
browser = shutil.which("msedge") or shutil.which("chrome") or shutil.which("chromium") or next(
    p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Google\Chrome\Application\chrome.exe") if os.path.exists(p))
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&display=swap">'
for page in sys.argv[2:]:
    html = open(page, encoding="utf8").read()
    css = "".join(re.findall(r"<style>.*?</style>", html.split("<!--i18n-->")[0], re.S))
    name = pathlib.Path(page).resolve().parent.name
    for n, svg in enumerate(re.findall(r"<svg[^>]*viewBox.*?</svg>", html, re.S)):
        _, _, w, h = map(float, re.search(r'viewBox="([^"]+)"', svg).group(1).split())
        doc, shot = out / f"{name}-{n}.html", out / f"{name}-{n}.png"
        doc.write_text(f'<!DOCTYPE html><meta charset="utf-8">{FONT}{css}<body style="margin:0;width:1000px"><div class="frame">{svg}</div>', encoding="utf8")
        subprocess.run([browser, "--headless", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000",
                        f"--window-size=1000,{round(1000 * h / w) + 2}", f"--screenshot={shot}", doc.as_uri()], capture_output=True, check=True)
        print(shot)
