import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scene import favicon_svg, favicon_grid, scene_svg, door_svg

SRC = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(SRC)
OUT = os.path.join(S, 'site')
SITE = 'https://holdinggroundproject.org'
INK, ACID = (7, 11, 26), (200, 255, 46)


def founder():
    d = os.path.join(OUT, 'assets', 'img'); os.makedirs(d, exist_ok=True)
    im = Image.open(os.path.join(S, 'canvas', 'founder.jpg')).convert('RGB')
    for w in (480, 920):
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if w != im.width else im
        r.save(os.path.join(d, f'founder-{w}.jpg'), quality=82, optimize=True, progressive=True)
        r.save(os.path.join(d, f'founder-{w}.webp'), quality=80, method=6)


def icon(size, pad_cells=0):
    cells = 9 + pad_cells * 2
    im = Image.new('RGB', (cells, cells), INK)
    for x, y in favicon_grid():
        im.putpixel((x + pad_cells, y + pad_cells), ACID)
    return im.resize((size, size), Image.NEAREST)


def icons():
    open(os.path.join(OUT, 'favicon.svg'), 'w').write(favicon_svg())
    # .ico needs sizes that are multiples of the 9-cell grid to stay crisp
    ico = icon(288)
    ico.save(os.path.join(OUT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    icon(180, pad_cells=2).save(os.path.join(OUT, 'apple-touch-icon.png'), optimize=True)
    icon(192, pad_cells=1).save(os.path.join(OUT, 'icon-192.png'), optimize=True)
    icon(512, pad_cells=1).save(os.path.join(OUT, 'icon-512.png'), optimize=True)
    json.dump({
        "name": "Holding Ground", "short_name": "Holding Ground",
        "description": "Private, low-barrier places to live in Durango, Colorado. Your own door that locks.",
        "start_url": "/", "display": "browser", "background_color": "#070B1A", "theme_color": "#070B1A",
        "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]
    }, open(os.path.join(OUT, 'site.webmanifest'), 'w'), indent=2)


def text_files():
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    urls = [('/', '1.0'), ('/the-gap/', '0.8'), ('/give/', '0.9')]
    body = ''.join(f'  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>2026-09-23</lastmod>\n    <priority>{p}</priority>\n  </url>\n' for u, p in urls)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')
    open(os.path.join(OUT, '_headers'), 'w').write(
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n\n"
        "/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n\n"
        "/assets/*\n  Cache-Control: public, max-age=86400\n")
    open(os.path.join(OUT, '_redirects'), 'w').write(
        "/gap      /the-gap/  301\n/donate   /give/     301\n/give-now /give/     301\n")


async def og_image():
    ff = os.path.join(OUT, 'assets', 'fonts')
    html = f'''<!doctype html><html><head><style>
@font-face{{font-family:U;src:url('file://{ff}/unbounded-900.woff2');font-weight:900}}
@font-face{{font-family:P;src:url('file://{ff}/silkscreen-400.woff2')}}
body{{margin:0}} .c{{width:1200px;height:630px;position:relative;overflow:hidden;background:#070B1A;color:#EEF1FF}}
.c svg.scene{{position:absolute;inset:0;width:100%;height:100%}}
.t{{position:absolute;left:64px;top:64px;right:64px;display:flex;flex-direction:column;gap:28px}}
.l{{font-family:P;font-size:20px;letter-spacing:.08em;text-transform:uppercase;color:#C8FF2E;display:flex;align-items:center;gap:16px}}
h1{{margin:0;font-family:U;font-weight:900;text-transform:uppercase;letter-spacing:-.03em;line-height:.92;font-size:76px;text-shadow:0 3px 0 rgba(7,11,26,.7)}}
h1 span{{color:#C8FF2E}}
.u{{position:absolute;left:64px;bottom:40px;font-family:P;font-size:20px;letter-spacing:.06em;color:#EEF1FF;text-transform:uppercase;background:#070B1A;padding:8px 12px;border:2px solid #C8FF2E}}
</style></head><body><div class="c">{scene_svg(flakes=0)}
<div class="t"><div class="l">{door_svg(30)}Holding Ground · Durango, Colorado</div>
<h1>Home is not<br>a program.<br><span>It's a door<br>that locks.</span></h1></div>
<div class="u">holdinggroundproject.org</div></div></body></html>'''
    p = os.path.join(S, 'og.html'); open(p, 'w').write(html)
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        pg = await br.new_page(viewport={'width': 1200, 'height': 630})
        await pg.goto('file://' + p); await pg.wait_for_timeout(800)
        await pg.screenshot(path=os.path.join(OUT, 'og-image.png'), clip={'x': 0, 'y': 0, 'width': 1200, 'height': 630})
        await br.close()
    im = Image.open(os.path.join(OUT, 'og-image.png')).convert('RGB')
    im = im.quantize(colors=128, method=Image.MEDIANCUT).convert('RGB')
    im.save(os.path.join(OUT, 'og-image.png'), optimize=True)


if __name__ == '__main__':
    founder(); icons(); text_files(); asyncio.run(og_image())
    for root, _, files in os.walk(OUT):
        for f in sorted(files):
            p = os.path.join(root, f); print(os.path.relpath(p, OUT), os.path.getsize(p))
