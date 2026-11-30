#!/usr/bin/env python3
"""Draw the picture that LinkedIn, Teams, WhatsApp and others show when someone shares a link to the site.

Writes assets/uknoc-share.png (1200 x 627, the size LinkedIn asks for), using the Council seal from
assets/uknoc-seal.svg and the site's colours and fonts. The pages point to it with their
"og:image" tag (see HEAD in tools/build_noc.py).

Run it only when the words or the look change:  python3 tools/make_share_image.py
It needs Playwright and Google Chrome, like tools/make_emblem.py --render.
"""
from io import BytesIO
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "assets" / "uknoc-share.png"
W, H = 1200, 627

FONT_LINK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700'
             '&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap">')


def card_html():
    seal = (SITE / "assets" / "uknoc-seal.svg").read_text(encoding="utf-8").strip()
    seal = seal.replace("<svg ", '<svg width="330" height="330" style="display:block" ', 1)
    return f"""<!doctype html><html><head><meta charset="utf-8">{FONT_LINK}<style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{background:linear-gradient(135deg,#0b4a55 0%,#0d3a43 58%,#0a2f37 100%);color:#d5e4e7;
  font-family:Inter,system-ui,sans-serif;display:flex;align-items:center;gap:64px;padding:0 84px;box-sizing:border-box}}
.seal{{flex:none}}
.rule{{display:flex;gap:7px;margin-bottom:26px}}
.rule i{{display:block;width:46px;height:7px;border-radius:2px}}
h1{{font-family:Newsreader,Georgia,serif;font-weight:700;font-size:76px;line-height:1.0;letter-spacing:-.02em;color:#f4f8f8;margin:0 0 22px}}
.sub{{font-size:30px;line-height:1.3;margin:0 0 26px;color:#d5e4e7}}
.who{{display:flex;flex-wrap:wrap;gap:8px 26px;font-size:23px;font-weight:600;color:#a9c3c8;margin:0 0 34px}}
.who span{{display:inline-flex;align-items:center;gap:10px}}
.who b{{display:inline-block;width:14px;height:14px;border-radius:50%}}
.url{{font-size:27px;font-weight:700;color:#ffcf5c;letter-spacing:.01em}}
</style></head><body>
<div class="seal">{seal}</div>
<div>
<div class="rule"><i style="background:#8ab4ff"></i><i style="background:#ff8f6b"></i><i style="background:#ffcf5c"></i></div>
<h1>UK National<br>Offset Council</h1>
<p class="sub">An informal, independent forum<br>on the UK Offset Policy</p>
<p class="who"><span><b style="background:#8ab4ff"></b>Government</span><span><b style="background:#ff8f6b"></b>UK companies</span><span><b style="background:#ffcf5c"></b>Overseas suppliers</span></p>
<div class="url">nationaloffsetcouncil.uk</div>
</div>
</body></html>"""


def main():
    from PIL import Image
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        pg = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.set_content(card_html(), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        data = pg.screenshot()
        browser.close()
    img = Image.open(BytesIO(data)).convert("RGB")
    assert img.size == (W, H), img.size
    img.save(OUT, optimize=True)
    print(f"wrote {OUT.relative_to(SITE)}: {W} x {H}, {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
