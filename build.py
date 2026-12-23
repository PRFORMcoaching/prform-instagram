"""Render PR.FORM Instagram carousel slides (1080 x 1350 JPEG) from a post.json.

Usage: python3 build.py posts/<folder>
Needs: pip install playwright, and a Chrome or Chromium (set CHROME to its path if it is not found).
"""
import asyncio, html, json, os, pathlib, shutil, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent
A = ROOT / "assets"
F = (A / "fonts").as_uri()
HEAD = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:Jost;font-weight:400;src:url({F}/jost-latin-400-normal.woff2) format('woff2')}}
@font-face{{font-family:Jost;font-weight:600;src:url({F}/jost-latin-600-normal.woff2) format('woff2')}}
@font-face{{font-family:Jost;font-weight:800;src:url({F}/jost-latin-800-normal.woff2) format('woff2')}}
html,body{{margin:0}}
</style></head><body>"""
BOX = "position: relative; width: 1080px; height: 1350px; box-sizing: border-box; overflow: hidden; font-family: Jost, sans-serif;"
e = html.escape


def logo(name):
    return f'<img src="{(A / name).as_uri()}" alt="PR.FORM" style="width: 248px; height: 44px; display: block">'


def dot(size=16):
    return f'<span style="width: {size}px; height: {size}px; border-radius: 50%; background: #c5d877; display: inline-block"></span>'


def word(text, fill, stroke):
    return (f'<div style="position: absolute; left: 44px; bottom: -58px; font-size: 250px; line-height: 1; font-weight: 800; '
            f'letter-spacing: -5px; text-transform: uppercase; color: {fill}; -webkit-text-stroke: 6px {stroke}; '
            f'paint-order: stroke fill; white-space: nowrap">{e(text)}</div>')


def top(logo_name, right, colour):
    return (f'<div style="display: flex; justify-content: space-between; align-items: center">{logo(logo_name)}'
            f'<div style="font-size: 28px; font-weight: 600; color: {colour}">{e(right)}</div></div>')


def cover(s, n, total):
    photo = (A / "photos" / s["photo"]).as_uri()
    return HEAD + f"""<div style="{BOX} background: #152637; color: #ffffff">
<img src="{photo}" style="position: absolute; left: 0; top: 0; width: 1080px; height: 810px; object-fit: cover; display: block">
<div style="position: absolute; left: 0; top: 0; width: 100%; height: 812px; background: linear-gradient(180deg, rgba(21,38,55,0.45) 0%, rgba(21,38,55,0) 28%, rgba(21,38,55,0) 55%, #152637 100%)"></div>
{word(s["word"], "#152637", "#c5d877")}
<div style="position: absolute; inset: 0; box-sizing: border-box; padding: 72px 80px 300px; display: flex; flex-direction: column; justify-content: space-between">
{top("logo-white.png", "Swipe", "#c9d5df")}
<div style="display: flex; flex-direction: column; gap: 28px">
<div style="display: flex; align-items: center; gap: 16px; font-size: 30px; font-weight: 600; color: #c5d877">{dot()}<span>{e(s["eyebrow"])}</span></div>
<h1 style="margin: 0; font-size: 92px; line-height: 1.02; font-weight: 800; letter-spacing: -2.5px">{e(s["headline"])}</h1>
<div style="font-size: 34px; font-weight: 400; color: #ecf2d2">{e(s.get("sub", ""))}</div>
</div></div></div></body></html>"""


def body(s, n, total):
    return HEAD + f"""<div style="{BOX} background: #152637; color: #ffffff; padding: 72px 80px 80px; display: flex; flex-direction: column; justify-content: space-between">
{top("logo-white.png", f"{n} / {total}", "#c9d5df")}
<div style="display: flex; flex-direction: column; gap: 36px">
<div style="font-size: {s.get("size", 420)}px; line-height: 0.82; font-weight: 800; letter-spacing: -10px; color: #152637; -webkit-text-stroke: 8px #c5d877; paint-order: stroke fill">{e(str(s["number"]))}</div>
<h1 style="margin: 0; font-size: 100px; line-height: 0.96; font-weight: 800; letter-spacing: -3px; text-transform: uppercase">{e(s["headline"])}</h1>
<p style="margin: 0; font-size: 44px; line-height: 1.3; font-weight: 400; color: #c9d5df; max-width: 880px; text-wrap: balance">{e(s["text"])}</p>
</div>
<div style="display: flex; justify-content: space-between; align-items: center; border-top: 2px solid #243f59; padding-top: 32px">
<div style="display: flex; align-items: center; gap: 16px; font-size: 28px; font-weight: 600; color: #c5d877">{dot(14)}<span>{e(s["footer"])}</span></div>
<div style="font-size: 28px; font-weight: 400; color: #c9d5df">prformcoaching.com</div>
</div></div></body></html>"""


def close(s, n, total):
    return HEAD + f"""<div style="{BOX} background: #c5d877; color: #152637">
{word(s["word"], "#c5d877", "#243f59")}
<div style="position: absolute; inset: 0; box-sizing: border-box; padding: 72px 80px 320px; display: flex; flex-direction: column; justify-content: space-between">
{top("logo-navy.png", f"{n} / {total}", "#243f59")}
<div style="display: flex; flex-direction: column; gap: 40px; align-items: flex-start">
<h1 style="margin: 0; font-size: 112px; line-height: 0.98; font-weight: 800; letter-spacing: -3px; text-transform: uppercase">{e(s["headline"])}</h1>
<div style="background: #152637; color: #c5d877; font-size: 44px; font-weight: 600; padding: 26px 48px; border-radius: 99px">{e(s["pill"])}</div>
<p style="margin: 0; font-size: 40px; line-height: 1.3; font-weight: 400; color: #243f59; max-width: 820px">{e(s["text"])}</p>
</div></div></div></body></html>"""


KINDS = {"cover": cover, "body": body, "close": close}


def chrome():
    for c in (os.environ.get("CHROME"), "/usr/bin/google-chrome", shutil.which("chromium"), shutil.which("chromium-browser")):
        if c and os.path.exists(c):
            return c
    return None


async def main(folder):
    post = json.loads((folder / "post.json").read_text())
    slides = post["slides"]
    out = folder / "slides"
    out.mkdir(exist_ok=True)
    tmp = folder / ".html"
    tmp.mkdir(exist_ok=True)
    async with async_playwright() as p:
        exe = chrome()
        b = await p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"]) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(slides, 1):
            f = tmp / f"{i:02d}.html"
            f.write_text(KINDS[s["type"]](s, i, len(slides)))
            await pg.goto(f.as_uri())
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(200)
            if not await pg.evaluate("document.fonts.check('800 20px Jost')"):
                raise SystemExit("Jost did not load")
            await pg.screenshot(path=str(out / f"slide-{i:02d}.jpg"), type="jpeg", quality=92)
            print("rendered", i, "of", len(slides))
        await b.close()
    shutil.rmtree(tmp)


if __name__ == "__main__":
    asyncio.run(main(pathlib.Path(sys.argv[1]).resolve()))
