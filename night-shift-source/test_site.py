import asyncio, json, os, subprocess, sys, time, re
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(S, 'site')
SHOTS = os.path.join(S, 'shots'); os.makedirs(SHOTS, exist_ok=True)
AXE = open(os.path.join(S, 'tools', 'node_modules', 'axe-core', 'axe.min.js')).read()
PORT = 8765
BASE = f'http://127.0.0.1:{PORT}'
PAGES = ['/', '/the-gap/', '/give/', '/thank-you/', '/404.html']
WIDTHS = [360, 390, 768, 1024, 1440]


async def main():
    from playwright.async_api import async_playwright
    problems = []
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for path in PAGES:
            for w in WIDTHS:
                ctx = await br.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=1)
                pg = await ctx.new_page()
                errs, bad = [], []
                pg.on('console', lambda m, errs=errs: errs.append(m.text) if m.type == 'error' else None)
                pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
                pg.on('response', lambda r, bad=bad: bad.append(f'{r.status} {r.url}') if r.status >= 400 and '127.0.0.1' in r.url and not r.url.endswith('/nope') else None)
                await pg.goto(BASE + path, wait_until='networkidle')
                await pg.wait_for_timeout(500)
                ov = await pg.evaluate("""() => {
                  const W = document.documentElement.clientWidth; const out = [];
                  document.querySelectorAll('body *').forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width && (r.right > W + 1) && getComputedStyle(el).position !== 'fixed' && !el.closest('svg.scene') && !el.closest('.skip')) {
                      out.push(el.tagName + '.' + (el.className && el.className.baseVal === undefined ? el.className : '') + ' ' + Math.round(r.right));
                    }
                  });
                  return {scrollW: document.documentElement.scrollWidth, W, out: out.slice(0, 8)};
                }""")
                if ov['scrollW'] > ov['W'] or ov['out']:
                    problems.append(f'OVERFLOW {path} @{w}: {ov}')
                fonts = await pg.evaluate("() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family)")
                if w == 1440 and path == '/':
                    print('fonts loaded:', sorted(set(fonts)))
                small = await pg.evaluate("""() => [...document.querySelectorAll('a, button')].filter(el => {
                    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
                    return r.width > 0 && cs.visibility !== 'hidden' && (r.height < 24 || r.width < 24) && !el.classList.contains('skip');
                  }).map(el => (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 30) + ' ' + Math.round(el.getBoundingClientRect().height))""")
                if small:
                    problems.append(f'SMALL TARGETS {path} @{w}: {small[:6]}')
                if errs: problems.append(f'CONSOLE {path} @{w}: {errs}')
                if bad: problems.append(f'HTTP {path} @{w}: {bad}')
                if w in (390, 1440):
                    await pg.screenshot(path=os.path.join(SHOTS, f"{path.strip('/').replace('/', '_').replace('.html','') or 'home'}_{w}.png"), full_page=True)
                if w == 1440 or w == 390:
                    await pg.add_script_tag(content=AXE)
                    res = await pg.evaluate("async () => { const r = await axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21aa','best-practice']}); return r.violations.map(v => ({id: v.id, impact: v.impact, n: v.nodes.length, t: v.nodes.slice(0,3).map(n => n.target.join(' '))})); }")
                    if res: problems.append(f'AXE {path} @{w}: {json.dumps(res)}')
                await ctx.close()

        # behavior: mobile menu, manifesto pager, reduced motion, no-JS
        ctx = await br.new_context(viewport={'width': 390, 'height': 844})
        pg = await ctx.new_page()
        await pg.goto(BASE + '/', wait_until='networkidle')
        vis0 = await pg.is_visible('#nav-links')
        await pg.click('.menu-btn')
        vis1 = await pg.is_visible('#nav-links a[href="/the-gap/"]')
        exp = await pg.get_attribute('.menu-btn', 'aria-expanded')
        await pg.keyboard.press('Escape')
        vis2 = await pg.is_visible('#nav-links')
        print('menu: hidden-at-start', not vis0, '| opens', vis1, exp, '| esc closes', not vis2)
        if vis0 or not vis1 or vis2: problems.append('MENU behaviour wrong')
        shown = await pg.evaluate("() => [...document.querySelectorAll('.m-art')].map(a => !a.hidden)")
        await pg.click('[data-m-next]')
        shown2 = await pg.evaluate("() => [...document.querySelectorAll('.m-art')].map(a => !a.hidden)")
        await pg.click('#m-tab-4')
        shown3 = await pg.evaluate("() => [...document.querySelectorAll('.m-art')].map(a => !a.hidden)")
        await pg.click('[data-m-next]')
        shown4 = await pg.evaluate("() => [...document.querySelectorAll('.m-art')].map(a => !a.hidden)")
        cnt = await pg.text_content('[data-m-count]')
        print('pager:', shown, shown2, shown3, shown4, 'count', cnt)
        if shown != [True, False, False, False] or shown2 != [False, True, False, False] or shown3 != [False, False, False, True] or shown4 != [True, False, False, False]:
            problems.append('PAGER behaviour wrong')
        # manifesto height stays put across articles (desktop)
        await ctx.close()
        ctx = await br.new_context(viewport={'width': 1440, 'height': 900})
        pg = await ctx.new_page(); await pg.goto(BASE + '/', wait_until='networkidle')
        hs = []
        for n in range(1, 5):
            await pg.click(f'#m-tab-{n}')
            hs.append(await pg.evaluate("() => Math.round(document.querySelector('.manifesto').getBoundingClientRect().height)"))
        print('manifesto heights desktop', hs)
        if len(set(hs)) > 1: problems.append(f'PAGER jumps {hs}')
        # animation running
        t1 = await pg.evaluate("() => [...document.querySelectorAll('.scene .f')].map(e => getComputedStyle(e).transform).join()")
        await pg.wait_for_timeout(700)
        t2 = await pg.evaluate("() => [...document.querySelectorAll('.scene .f')].map(e => getComputedStyle(e).transform).join()")
        anim = await pg.evaluate("() => document.getAnimations().length")
        print('snow moving:', t1 != t2, '| animations:', anim)
        await pg.screenshot(path=os.path.join(SHOTS, 'hero_frame_a.png'), clip={'x': 0, 'y': 0, 'width': 1440, 'height': 1000})
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=os.path.join(SHOTS, 'hero_frame_b.png'), clip={'x': 0, 'y': 0, 'width': 1440, 'height': 1000})
        await ctx.close()
        ctx = await br.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
        pg = await ctx.new_page(); await pg.goto(BASE + '/', wait_until='networkidle')
        anim = await pg.evaluate("() => document.getAnimations().length")
        print('reduced motion animations:', anim)
        if anim: problems.append('REDUCED MOTION still animating')
        await ctx.close()
        ctx = await br.new_context(viewport={'width': 390, 'height': 844}, java_script_enabled=False)
        pg = await ctx.new_page(); await pg.goto(BASE + '/', wait_until='networkidle')
        arts = await pg.evaluate("() => [...document.querySelectorAll('.m-art')].filter(a => a.offsetHeight > 0).length")
        navv = await pg.is_visible('#nav-links a[href="/give/"]')
        print('no-JS: articles visible', arts, '| nav links visible', navv)
        await pg.screenshot(path=os.path.join(SHOTS, 'nojs_390.png'), full_page=True)
        if arts != 4 or not navv: problems.append('NO-JS fallback wrong')
        await ctx.close()
        # 404 route and redirects are Netlify-side; check internal links resolve
        ctx = await br.new_context(); pg = await ctx.new_page()
        seen = set()
        for path in PAGES[:3]:
            await pg.goto(BASE + path)
            hrefs = await pg.evaluate("() => [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href'))")
            for h in hrefs:
                if h.startswith('/') and h not in seen:
                    seen.add(h)
                    r = await pg.request.get(BASE + h.split('#')[0])
                    if r.status != 200: problems.append(f'LINK {h} -> {r.status}')
                    if '#' in h:
                        anchor = h.split('#')[1]
                        await pg.goto(BASE + h)
                        if not await pg.query_selector('#' + anchor): problems.append(f'ANCHOR missing {h}')
        print('internal links checked:', sorted(seen))
        await ctx.close()
        await br.close()
    print('\n'.join(problems) if problems else 'NO PROBLEMS')


if __name__ == '__main__':
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        asyncio.run(main())
    finally:
        srv.terminate()
