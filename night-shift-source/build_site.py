import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import scene_svg, door_svg

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(SRC), 'site')
SITE = 'https://holdinggroundproject.org'
# Stripe payment links (created Dec 2, 2026: no tax line, not-yet-deductible note, redirect to /thank-you/)
MONTHLY_10 = 'https://buy.stripe.com/8x28wPa9LeZheqmcAb3Nm05'
MONTHLY = 'https://buy.stripe.com/fZufZh95H3gzbea43F3Nm06'      # $25 a month, the default monthly ask
MONTHLY_50 = 'https://buy.stripe.com/7sY6oH95HdVd81YgQr3Nm07'
ONCE = 'https://donate.stripe.com/8x2dR96XzcR981YdEf3Nm04'      # one-time, donor chooses the amount


def src(url, tag):
    # client_reference_id is recorded on the Stripe payment, so each button's gifts can be told apart
    return f'{url}?client_reference_id={tag}'
EMAIL = 'benj@holdinggroundproject.org'

# ---- the one place the fundraising numbers live -------------------------
RAISED = 3350
GOAL = 50000
PCT = round(RAISED / GOAL * 100, 1)          # 6.7
RAISED_S = f'${RAISED:,}'
GOAL_S = f'${GOAL:,}'
# --------------------------------------------------------------------------

DOOR = door_svg(26)

# Cache-busting version for site.css / site.js: /assets/* is cached for a day, so the
# link changes whenever either file changes and browsers fetch the new copy.
import hashlib
ASSET_V = hashlib.sha1(b''.join(open(os.path.join(SRC, f), 'rb').read() for f in ('site.css', 'site.js'))).hexdigest()[:8]


def head(title, desc, path, og_title=None, jsonld=None, robots='index, follow'):
    url = SITE + path
    og_title = og_title or title
    ld = f'\n<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    return f'''<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="author" content="Holding Ground">
<meta name="theme-color" content="#070B1A">
<meta name="color-scheme" content="dark">
<meta name="geo.region" content="US-CO">
<meta name="geo.placename" content="Durango, Colorado">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Holding Ground">
<meta property="og:locale" content="en_US">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Holding Ground — Home is not a program. It's a door that locks. Durango, Colorado.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/unbounded-900.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/silkscreen-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
<script>document.documentElement.classList.add("js")</script>
<script src="/assets/site.js?v={ASSET_V}" defer></script>{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''


def strip(on_give=False):
    href = '#give-now' if on_give else '/give/'
    return f'''<aside class="strip" aria-label="Stage One fundraising progress">
<div class="wrap">
<ul>
<li class="hide-sm">Stage one — opening the first doors</li>
<li>{RAISED_S} raised of {GOAL_S}</li>
<li class="hide-sm">First doors within a year</li>
</ul>
<a href="{href}">Give now →</a>
</div>
</aside>
'''


def header(active):
    items = []
    for name, href in (('Home', '/'), ('The Gap', '/the-gap/'), ('Give', '/give/')):
        cur = ' aria-current="page"' if name == active else ''
        items.append(f'<li><a href="{href}"{cur}>{name}</a></li>')
    items.append(f'<li class="nav-donate"><a class="btn btn-p" href="/give/">Donate</a></li>')
    return f'''<header class="site-head">
<div class="wrap">
<a class="brand" href="/" aria-label="Holding Ground — home"><span class="d">Holding Ground</span>{DOOR}</a>
<nav aria-label="Main">
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav-links" aria-label="Open menu"><span></span><span></span><span></span></button>
<ul class="nav-links" id="nav-links">
{''.join(items)}
</ul>
</nav>
<a class="btn btn-p head-donate" href="/give/">Donate</a>
</div>
</header>
'''


def footer():
    return f'''<footer class="site-foot">
<div class="wrap">
<p class="d big" aria-hidden="true">Home is not<br>a program.<br><span class="acid">It's a door<br>that locks.</span></p>
<div class="foot-cols">
<div><span class="label">Contact</span><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+19708440163">970 · 844 · 0163</a></div>
<div><span class="label">Where</span><span>Durango, Colorado<br>La Plata County</span></div>
<div><span class="label">Record</span><span class="rec">Colorado nonprofit corporation · EIN 42-3677454 · formed July 2026 · 501(c)(3) application in progress</span></div>
</div>
<nav class="foot-nav" aria-label="Footer"><a href="/">Home</a><a href="/the-gap/">The Gap</a><a href="/give/">Give</a><a href="mailto:{EMAIL}?subject=Add%20me%20to%20the%20Holding%20Ground%20list">Join the list</a></nav>
</div>
</footer>
</body>
</html>
'''


def sec_head(num, label, title_html, hid, cls='h-sec'):
    return f'''<div class="sec-head">
<p class="label"><span class="num">{num}</span><span>{label}</span></p>
<h2 id="{hid}" class="d {cls}">{title_html}</h2>
</div>'''


def progress(big=False, hid='progress-title', tag='h2'):
    cls = 'progress progress-lg' if big else 'progress'
    mcls = 'meter meter-lg' if big else 'meter'
    return f'''<div class="{cls}">
<div class="progress-top">
<div>
<{tag} id="{hid}" class="label">Stage one — opening the first doors</{tag}>
<p class="amount">{RAISED_S}<span class="of"> / {GOAL_S}</span></p>
</div>
<p class="progress-meta">{PCT}% raised<br><span class="hide-sm">1 block = $1,000</span><span class="show-sm">1 block = $2,000</span></p>
</div>
<div class="{mcls}" role="progressbar" aria-label="Stage One raised to date" aria-valuemin="0" aria-valuemax="{GOAL}" aria-valuenow="{RAISED}" aria-valuetext="{RAISED_S} raised of {GOAL_S}" style="--pct: {PCT}%"></div>
<div class="progress-scale" aria-hidden="true"><span>$0</span><span>Raised to date</span><span>Goal {GOAL_S}</span></div>
</div>'''


STAT_PT = ('3,020', 'People counted across the region, January 2026 point-in-time count')
STAT_YR = ('7,400', 'Year-round regional figure, 2025 State of Homelessness Report')
STAT_AO = ('73%', 'Are adult-only households — no dependents')
STAT_GAP = ('$17,200', 'Annual gap between full-time minimum wage (2027) and what one adult needs here')


def cell(stat, text, acid=False):
    c = ' cell-acid' if acid else ''
    s = '' if acid else ''
    return f'<div class="cell{c}"><p class="stat{s}">{stat}</p><p>{text}</p></div>'


ARTICLES = [
    ("Homelessness is not a character flaw. ", "It's a design flaw.", "",
     "The system was built for categories — chronic, veteran, family. People don't live in categories. When you fall outside the boxes, the system pretends you don't exist. We don't."),
    ("A door you can close ", "is the minimum.", " Not the prize.",
     "Congregate sleeping costs you the rest, the hygiene and the schedule a job requires — and the job is the way out. Nobody rebuilds a life without a door they can close. That isn't a luxury you earn back; it's the minimum condition for standing up."),
    ("Dignity is not a reward for compliance. ", "It's the starting line.", "",
     "No hoops. No sermons. No proving you deserve a door. You get the door first — the rest follows, because it always has."),
    ("Revolutions don't start in committee. ", "They start with one door.", "",
     "We're not waiting for the system to fix itself. We're putting the proof on the table — one private room at a time, funded by neighbors who are done waiting too."),
]


def manifesto():
    tabs = ''.join(
        f'<button class="m-tab" type="button" role="tab" id="m-tab-{n}" aria-controls="m-art-{n}" aria-selected="{"true" if n == 1 else "false"}" aria-label="Article 0{n}">0{n}</button>'
        for n in range(1, 5))
    arts = ''.join(
        f'''<div class="m-art" id="m-art-{n}" role="tabpanel" aria-labelledby="m-tab-{n}">
<h3 class="d">{a}<em>{em}</em>{post}</h3>
<p>{body}</p>
</div>''' for n, (a, em, post, body) in enumerate(ARTICLES, 1))
    return f'''<section class="manifesto on-acid" aria-labelledby="manifesto-title" data-manifesto>
<div class="wrap">
<div class="m-top">
<h2 id="manifesto-title" class="px">The manifesto<span class="m-count-wrap" aria-hidden="true"> · <span data-m-count>01</span> of 04</span></h2>
<div class="m-tabs" role="tablist" aria-label="Manifesto articles">{tabs}</div>
</div>
<div class="m-panels">
{arts}
</div>
<div class="m-foot">
<div class="m-segs" aria-hidden="true"><span class="on"></span><span></span><span></span><span></span></div>
<div class="m-nav">
<button class="btn prev" type="button" data-m-prev>← Prev</button>
<button class="btn btn-ink" type="button" data-m-next>Next article →</button>
</div>
</div>
</div>
</section>'''


FOUNDER_IMG = '''<picture>
<source srcset="/assets/img/founder-480.webp 480w, /assets/img/founder-920.webp 920w" sizes="(max-width: 900px) 100vw, 40vw" type="image/webp">
<img src="/assets/img/founder-920.jpg" srcset="/assets/img/founder-480.jpg 480w, /assets/img/founder-920.jpg 920w" sizes="(max-width: 900px) 100vw, 40vw" width="920" height="1150" loading="lazy" decoding="async" alt="Benjamin Butler, founder and president of Holding Ground">
</picture>'''


# ============================================================ HOME
def page_home():
    ld = [{
        "@context": "https://schema.org", "@type": "NGO", "@id": SITE + "/#org",
        "name": "Holding Ground", "url": SITE + "/", "logo": SITE + "/icon-512.png",
        "image": SITE + "/og-image.png", "email": EMAIL, "telephone": "+1-970-844-0163",
        "foundingDate": "2026-07-08", "taxID": "42-3677454",
        "description": "Building private, dignified, low-barrier places to live for adults in Durango, Colorado who've lost their housing and are working, looking for work, or able to work.",
        "slogan": "Home is not a program. It's a door that locks.",
        "address": {"@type": "PostalAddress", "addressLocality": "Durango", "addressRegion": "CO", "addressCountry": "US"},
        "areaServed": {"@type": "AdministrativeArea", "name": "La Plata County, Colorado"},
        "founder": {"@type": "Person", "name": "Benjamin Butler", "jobTitle": "President & Founder"}
    }, {
        "@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#site",
        "url": SITE + "/", "name": "Holding Ground", "publisher": {"@id": SITE + "/#org"}
    }]
    h = head('Holding Ground | Durango Housing Nonprofit — Your Own Door That Locks',
             "Holding Ground is building private, dignified, low-barrier places to live for adults in Durango, Colorado who've lost their housing and are working, looking for work, or able to work. Your own door that locks.",
             '/', og_title="Home is not a program. It's a door that locks.", jsonld=ld)
    body = f'''{strip()}{header('Home')}
<main id="main">
<section class="hero" aria-labelledby="hero-title">
<div class="hero-art">{scene_svg()}</div>
<div class="hero-copy">
<div class="wrap">
<p class="label">Durango, Colorado · Est. 2026</p>
<h1 id="hero-title" class="d h-hero">Home is not<br class="br-lg"> a program.<br> <span class="acid">It's a door<br class="br-lg"> that locks.</span></h1>
</div>
</div>
</section>
<div class="hero-intro">
<div class="wrap">
<p class="body lead">The system hands out cots, waitlists, and categories. We're building something else: <strong>a private place to live</strong> — a real room, a real door, and the dignity to stand back up on their own terms.</p>
<div class="btns"><a class="btn btn-p" href="/give/">Donate now</a><a class="btn btn-g" href="/the-gap/">See the gap</a></div>
</div>
</div>

<section class="sec band" aria-labelledby="progress-title">
<div class="wrap">
{progress()}
<div class="btns"><a class="btn btn-p" href="{src(MONTHLY, 'home-progress-monthly')}">Give monthly</a><a class="btn btn-g" href="{src(ONCE, 'home-progress-once')}">Give once</a></div>
</div>
</section>

<section class="sec" aria-labelledby="shape-title">
<div class="wrap">
{sec_head('01', 'The shape of the problem', 'Rural homelessness<br> is single adults.', 'shape-title')}
<div class="cells">
{cell(*STAT_PT)}
{cell(*STAT_AO, acid=True)}
{cell(*STAT_GAP)}
</div>
<p><a class="more" href="/the-gap/">Read the whole gap →</a></p>
</div>
</section>

<section class="sec" aria-labelledby="move-title">
<div class="wrap">
{sec_head('02', 'How we move', "Help first.<br> <span class='acid'>Build later.</span>", 'move-title')}
<div class="stages">
<div class="stage now"><p class="label">Stage one · Now</p><h3 class="d h-card">Build the machine that can hold the money</h3><p class="body">Federal tax exemption, a governing board, insurance and financial controls. <strong>This is the stage your gift funds today.</strong></p></div>
<div class="stage next"><p class="label" style="color: var(--white)">Stage two · Within a year</p><h3 class="d h-card">Doors, in buildings that already exist</h3><p class="body">We plan to lease roughly <strong>ten existing units</strong>. No construction. No zoning fight.</p></div>
<div class="stage"><p class="label mute">Stage three · Later</p><h3 class="d h-card">Build what does not exist yet</h3><p class="body">Permanent housing designed from the ground up for this population.</p></div>
</div>
<p><a class="more" href="/give/#stages">The full plan →</a></p>
</div>
</section>

{manifesto()}

<section class="sec" aria-labelledby="why-title">
<div class="wrap">
<div class="founder">
<figure>
<div class="photo">{FOUNDER_IMG}</div>
<figcaption><span>Benjamin Butler</span><span class="acid">President &amp; Founder</span></figcaption>
</figure>
<div class="words">
<p class="label">Why I'm building this</p>
<h2 id="why-title" class="d">I did everything right and still ended up living in my vehicle.</h2>
<p class="body">I was working the whole time — and turned down, over and over, by housing agencies and government programs because I didn't fit their classifications. The market was built for someone else, and no real solution existed. Not in any form that actually reached working people like me.</p>
<p class="body">That's not a story I read in a report. It's the design flaw I've been living inside of, and it's the reason I can tell you exactly where the seams are.</p>
<p class="sign">So I'm opening it. Holding Ground, one door at a time.</p>
</div>
</div>
</div>
</section>
</main>
'''
    return h + body + footer()


# ============================================================ GAP
def door_card(status, name, meta, built, why):
    return f'''<article class="door">
<div class="door-art" aria-hidden="true"><i></i><i></i><b></b><strong>{status}</strong></div>
<div>
<h3 class="d h-card">{name}</h3>
<p class="meta">{meta}</p>
</div>
<dl>
<div><dt>Built for</dt><dd>{built}</dd></div>
<div><dt>Why it doesn't reach this person</dt><dd>{why}</dd></div>
<div class="visually-hidden"><dt>Status</dt><dd>{status}</dd></div>
</dl>
</article>'''


def bar(label, amount, pct, color, fill_color=None):
    return f'''<div class="bar">
<div class="bar-top"><span>{label}</span><span style="color: {color}">{amount}</span></div>
<div class="bar-track" aria-hidden="true"><div class="bar-fill" style="width: {pct}%; background: {fill_color or color}"></div></div>
</div>'''


def page_gap():
    h = head('The Gap: Homelessness in Durango and La Plata County | Holding Ground',
             "Rural homelessness in La Plata County is mostly single adults. The only year-round shelter is full, supportive housing requires a disability, and vouchers need a landlord. Here is the gap, and the math behind it.",
             '/the-gap/', og_title="Nobody has to do anything wrong. — The Gap")
    body = f'''{strip()}{header('The Gap')}
<main id="main">
<section class="sec" aria-labelledby="gap-title">
<div class="wrap">
<p class="label">The gap</p>
<h1 id="gap-title" class="d h-page">Nobody has to<br> <span class="acid">do anything wrong.</span></h1>
<p class="body lead">The gap isn't produced by bad decisions. It's produced by subtraction.</p>
</div>
</section>

<section class="sec" aria-labelledby="shape-title">
<div class="wrap">
{sec_head('01', 'The shape of the problem', 'Rural homelessness<br> is single adults.', 'shape-title')}
<p class="body">La Plata County sits in Colorado's Balance of State Continuum of Care — 54 rural and non-metro counties. The regional data says something most people find surprising.</p>
<div class="cells">
{cell(*STAT_PT)}
{cell(*STAT_YR)}
{cell(*STAT_AO, acid=True)}
</div>
<div class="bars" style="gap: 20px">
<div class="sleep-scale"><span>Where they actually sleep · region-wide</span><span class="mute hide-sm">1 block ≈ 60 people</span><span class="mute show-sm">1 block ≈ 120 people</span></div>
<div class="meter meter-light" role="img" aria-label="2,059 unsheltered and 961 sheltered, region-wide" style="--pct: 68.2%"></div>
<div class="sleep-scale"><span class="acid">Unsheltered 2,059</span><span class="mute">Sheltered 961</span></div>
<p class="body">Roughly two out of every three people counted had no shelter at all. Not a bed in a crowded room — nothing.</p>
</div>
<div class="callout split">
<h3 class="d h-sub">Treat these numbers as a floor, not an estimate.</h3>
<p class="body small">Point-in-time counts miss people badly in rural areas. Someone sleeping in a vehicle, staying on a friend's couch, or paying for a motel room on a single night in January is difficult or impossible to count. A 2022 community survey estimated more than 400 people unhoused in La Plata County alone. Every figure on this page is the conservative one.</p>
</div>
</div>
</section>

<section class="sec" aria-labelledby="doors-title">
<div class="wrap">
{sec_head('02', 'What exists here', "Two doors.<br> <span class='acid'>Neither one opens.</span>", 'doors-title')}
<p class="body">People assume a town this size has a thin safety net. It doesn't have a thin one. It has a specific one, built for specific people, and it works reasonably well for them.</p>
<div class="doors">
{door_card('No room', 'Durango Community Shelter', 'Volunteers of America · 35 beds · the only 24/7 year-round shelter in Southwest Colorado', 'Anyone in crisis. 279 guests in 2025, 9,300 nights.', 'Full nightly, with a standing waiting list. Congregate sleeping costs you the sleep, hygiene and schedule that holding a job requires. The job is the way out.')}
{door_card('Ineligible', 'Espero Apartments', 'Housing Solutions for the Southwest · 40 units · opened 2021', 'Permanent supportive housing. Requires 30% AMI or below, prior homelessness, and a disabling condition.', 'A working adult with no diagnosed disability does not qualify. Not a waitlist problem.')}
{door_card('No landlord', 'Vouchers &amp; rapid re-housing', 'Private rentals with subsidy', 'Households moved into private rentals with subsidy.', 'Requires a landlord willing to take the voucher. In a resort rental market at near-zero vacancy, that landlord is frequently not there.')}
</div>
<div class="split" style="border-top: 2px solid var(--line); padding-top: 56px">
<h3 class="d h-sub">What's absent is as telling as what's present.</h3>
<div style="display: flex; flex-direction: column; gap: 32px">
<p class="body">No safe-parking program. No transitional micro-unit deployment. No private, lockable place available flexibly outside the commercial motel market. Every asset above is either congregate crisis capacity or permanent housing gated on income and disability status. <strong class="acid">There is nothing between them.</strong></p>
<div class="aside-note"><p class="label mute">To be clear about our neighbors</p><p class="body">Volunteers of America and Housing Solutions do difficult work well, and their eligibility rules are written by the funding streams that pay for the units — not by them. This is not a criticism of any organization in this county. It's a description of a gap the funding structure creates and nobody is currently positioned to fill.</p></div>
</div>
</div>
</div>
</section>

<section class="sec" aria-labelledby="math-title">
<div class="wrap">
{sec_head('03', 'The arithmetic of falling out', "It's produced<br> <span class='acid'>by subtraction.</span>", 'math-title')}
<div class="cells">
{cell('$24.00', 'Hourly living wage, one adult, La Plata County')}
{cell('$15.71', 'Colorado minimum wage, January 2027')}
{cell(*STAT_GAP, acid=True)}
</div>
<div class="bars">
<h3 class="label">What 30% of income buys against what rent costs</h3>
{bar('Cheapest one-bedroom', '$1,512 / mo', 100, 'var(--white)')}
{bar('Affordable at living wage', '$1,248', 82.5, '#8C98D6', '#6F7BB8')}
{bar('Affordable at minimum wage', '$817', 54.0, 'var(--acid)')}
</div>
<p class="body"><strong>There is no full-time hourly job in this county that makes the cheapest one-bedroom affordable by the standard measure.</strong> Most people absorb the difference for a while — a second job, a roommate, the credit card. Then the transmission goes, or the hours get cut, and there's no cushion left, because the cushion was spent covering the gap.</p>
<div class="cells cells-2">
<div class="cell"><h3 class="label">What homes cost</h3><p class="body" style="font-size: 19px">Median in-town Durango home, Q1 2026: <strong>$940,000</strong>. Inflation-adjusted county median rose from $496,000 in 2013 to $675,000 by 2023 — up 36%.</p></div>
<div class="cell"><h3 class="label">What work pays</h3><p class="body" style="font-size: 19px">Inflation-adjusted average annual wage fell from <strong>$56,400</strong> in 2013 to <strong>$53,600</strong> in 2023. Real wages are roughly $3,000 lower than a decade ago.</p></div>
</div>
<p class="d pull">Prices up thirty-six percent. <span class="acid">Real wages down five.</span> Same decade, same county.</p>
</div>
</section>

<section class="sec" aria-labelledby="who-title">
<div class="wrap">
{sec_head('04', 'Who this is for', "The people<br> <span class='acid'>the system skips.</span>", 'who-title')}
<div class="cells cells-4">
<div class="cell"><span class="num-px" aria-hidden="true">01</span><h3 class="d h-card">Lost a home here</h3><p>Someone who had a place in La Plata County and lost it — last month or last year. Housing loss is fastest to fix early, and local work history moves you to the front of the line.</p></div>
<div class="cell"><span class="num-px" aria-hidden="true">02</span><h3 class="d h-card">Working, or able to</h3><p>A job and no address — or the job went the same month the housing did. Working, looking for work, or able to work. We don't gate on a pay stub; the intake window exists so you can get back to one.</p></div>
<div class="cell"><span class="num-px" aria-hidden="true">03</span><h3 class="d h-card">Outside the categories</h3><p>Not chronically homeless. No kids in tow. No documented disability. The boxes most programs are built to check — and the people left out when they don't fit.</p></div>
<div class="cell"><span class="num-px" aria-hidden="true">04</span><h3 class="d h-card">Ready to stand up</h3><p>People who don't need rescuing. They need a door, a little time, and the dignity to do the rest themselves.</p></div>
</div>
</div>
</section>

<section class="sec" aria-labelledby="biz-title">
<div class="wrap">
{sec_head('05', 'If you run something in this town', "You're already paying for this.<br> <span class='acid'>Just badly.</span>", 'biz-title')}
<p class="body">Housing instability arrives on a business disguised as turnover. The employee who quits with no notice and stops answering the phone often hasn't gone to a competitor — they've gone to a cheaper county. Every replacement costs a posting, a manager's hours, a training curve, and a stretch of degraded service customers notice.</p>
<div class="cells cells-2">
{cell('200', 'Durango School District staff who named housing costs as a primary barrier to staying — the district bought an apartment complex in response')}
{cell('7,500', 'People working retail, hospitality and recreation in La Plata County')}
</div>
<p class="body">In January 2026 the City of Durango's own housing division named affordability the single largest structural constraint on the city's economy and workforce stability. That's not an advocacy position — it's the municipality's assessment of its own economy.</p>
<div class="acid-band on-acid">
<h3 class="d h-sub">A door is retention infrastructure.</h3>
<p>Keeping one working person housed through a bad six months isn't charity aimed at a stranger. It's the labor pool your business draws from, funded before the loss instead of absorbed after it.</p>
</div>
</div>
</section>

<section class="cta-band" aria-labelledby="cta-title">
<div class="wrap">
<h2 id="cta-title" class="d">A door costs less<br> than a crisis.</h2>
<a class="btn btn-p btn-lg" href="/give/">Put something on the table →</a>
</div>
</section>
</main>
'''
    return h + body + footer()


# ============================================================ GIVE
def page_give():
    seats = '<span></span>' * 167
    h = head('Donate to Holding Ground — Durango Housing Nonprofit',
             f"Holding Ground is raising {GOAL_S} to open its first doors in Durango, Colorado. Give monthly or once. Privately funded, no government strings.",
             '/give/', og_title="A door costs less than a crisis. — Give to Holding Ground")
    body = f'''{strip(on_give=True)}{header('Give')}
<main id="main">
<section class="sec" aria-labelledby="give-title" style="border-bottom: 0">
<div class="wrap">
<p class="label">Put something on the table</p>
<h1 id="give-title" class="d h-page">A door<br> costs less<br> <span class="acid">than a crisis.</span></h1>
<p class="body lead">Holding Ground runs on people who decide this matters. No government strings. No waitlists for dignity. Neighbors funding a place for neighbors to land.</p>
<div class="btns"><a class="btn btn-p" href="{src(MONTHLY, 'give-hero-monthly')}">Give monthly</a><a class="btn btn-g" href="{src(ONCE, 'give-hero-once')}">Give once</a></div>
<p class="body small mute" style="margin-top: 20px">501(c)(3) application in progress · gifts are not yet tax-deductible · <a href="#tax-title" style="display: inline-block; padding-block: 6px">how your gift is treated</a></p>
</div>
</section>

<section class="sec" id="give-now" aria-labelledby="ways-title" style="border-top: 2px solid var(--line)">
<div class="wrap">
<h2 id="ways-title" class="visually-hidden">Ways to give</h2>
<div class="give-cards">
<div class="give-card monthly on-acid">
<p class="kicker">Recommended · Give monthly</p>
<ul class="amounts" aria-label="Choose a monthly amount">
<li><a href="{src(MONTHLY_10, 'give-chip-10')}" aria-label="Give $10 a month">$10<small>/mo</small></a></li>
<li class="pick"><a href="{src(MONTHLY, 'give-chip-25')}" aria-label="Give $25 a month">$25<small>/mo</small></a></li>
<li><a href="{src(MONTHLY_50, 'give-chip-50')}" aria-label="Give $50 a month">$50<small>/mo</small></a></li>
</ul>
<p>Recurring gifts are what let a young organization plan past the next quarter. A committed $10 or $25 a month is worth more to us than a larger one-time check, because it's the difference between a budget and a hope.</p>
<a class="btn btn-ink btn-lg" href="{src(MONTHLY, 'give-card-monthly')}" style="align-self: flex-start">Give $25 a month →</a>
</div>
<div class="give-card once">
<p class="kicker">Give once</p>
<p class="body">Every dollar of Stage One buys the ability to do Stage Two properly. A gift today isn't a gift to a filing cabinet — it's the shortest path between this page and somebody sleeping behind a door that locks.</p>
<a class="btn btn-g btn-lg" href="{src(ONCE, 'give-card-once')}" style="align-self: flex-start">Give once — any amount →</a>
</div>
</div>
</div>
</section>

<section class="sec band" aria-labelledby="progress-title">
<div class="wrap">
{progress(big=True)}
</div>
</section>

<section class="sec" aria-labelledby="adds-title">
<div class="wrap">
{sec_head('—', 'What monthly adds up to', "Small, steady,<br> <span class='acid'>and it adds up.</span>", 'adds-title')}
<div class="cells">
<div class="cell"><p class="label mute">$10 a month</p><p class="stat">$120</p><p>a year, from one neighbor.</p></div>
<div class="cell"><p class="label mute">$25 a month</p><p class="stat">$300</p><p>a year, from one neighbor.</p></div>
<div class="cell cell-acid"><p class="label" style="color: var(--ink)">167 neighbors at $25</p><p class="stat">$50,100</p><p>a year. All of Stage One, in twelve months.</p></div>
</div>
<div class="bars" style="gap: 20px">
<div class="sleep-scale"><span>167 neighbors · $25 a month · one year</span><span class="mute">1 block = 1 neighbor</span></div>
<div class="seats" aria-hidden="true">{seats}</div>
<div class="seat-foot">
<p class="body">That's the whole Stage One goal, from people who decided this matters. Or 417 neighbors at $10 a month. Either way, it's a number this town can reach.</p>
<a class="btn btn-p btn-lg" href="{src(MONTHLY, 'give-167-monthly')}">Be one of the 167 →</a>
</div>
</div>
</div>
</section>

<section class="sec" id="stages" aria-labelledby="stages-title">
<div class="wrap">
{sec_head('—', 'Where the money goes', "Help first.<br> <span class='acid'>Build later.</span>", 'stages-title')}
<p class="body">The temptation is to spend three years designing the perfect building while people sleep in cars. We're doing it the other way around. The first door opens in existing buildings, because existing buildings are already standing.</p>
<div class="stage-rows">
<div class="stage-row now">
<div class="when"><p class="label">Stage one</p><p class="d">Now</p><span class="tag">Your gift funds this</span></div>
<h3 class="d h-sub">Build the machine that can hold the money</h3>
<div><p class="body small">File the federal tax exemption. Seat a governing board with real oversight authority. Put insurance and financial controls in place, then make the first major fundraising push. Unglamorous, and non-negotiable — nobody should hand six figures to an organization that can't yet receipt it properly or has no board to answer to. <strong>This is the stage your gift funds today.</strong></p></div>
</div>
<div class="stage-row next">
<div class="when"><p class="label" style="color: var(--white)">Stage two</p><p class="d">Within<br> a year</p></div>
<h3 class="d h-sub">Doors, in buildings that already exist</h3>
<div><p class="body small">We plan to lease roughly <strong>ten existing units</strong> — rooms and apartments already standing in Durango — and operate them as private, low-barrier places to live. No construction. No zoning fight. No three-year permitting timeline. Someone sleeps behind a door that locks <strong>within a year</strong>.</p><p class="body small">Free through a defined intake window tied to a plan the participant writes, then graduated rates as income comes back online.</p></div>
</div>
<div class="stage-row">
<div class="when"><p class="label mute">Stage three</p><p class="d mute">Later</p></div>
<h3 class="d h-sub">Build what does not exist yet</h3>
<div><p class="body small">Once the model is proven and the organization is stable, we build permanent housing designed from the ground up for this population — not adapted from a template written for somebody else. It's the reason this organization exists rather than a smaller one. <strong>That's a longer conversation.</strong> Ask us in person.</p></div>
</div>
</div>
<div class="split">
<h3 class="d h-sub">The order is the strategy, not a compromise.</h3>
<p class="body small">Leasing existing rooms means we can be wrong cheaply, learn in months instead of years, and arrive at Stage Three with occupancy data instead of an architect's rendering. Every stage pays for the credibility to attempt the next one.</p>
</div>
</div>
</section>

<section class="sec" aria-labelledby="other-title">
<div class="wrap">
<h2 id="other-title" class="visually-hidden">Other ways to help</h2>
<div class="ways">
<div class="cell"><h3 class="label">Other ways in</h3><p>Capital is the obvious one and not always the most valuable. A landlord introduction, a property owner willing to talk about a block of units, a seat at a table you already sit at — any of these can move this further than a check.</p><a class="more" href="mailto:{EMAIL}">Email me directly →</a></div>
<div class="cell"><h3 class="label">Not ready to give?</h3><p>Ask to be on the list. You'll hear from me when there's something real to report — including what doesn't go well.</p><a class="more" href="mailto:{EMAIL}?subject=Add%20me%20to%20the%20Holding%20Ground%20list">Add me to the list →</a></div>
</div>
</div>
</section>

<section class="sec" aria-labelledby="tax-title" style="padding-block: 56px">
<div class="wrap">
<div class="tax">
<h2 id="tax-title" class="label mute">How your gift is treated</h2>
<p><strong>A gift today is not yet tax-deductible.</strong> Holding Ground is a Colorado nonprofit corporation, EIN 42-3677454, formed July 8, 2026, and our 501(c)(3) application is in progress. If the application is filed within 27 months of formation and recognition is granted, exemption is retroactive to July 8, 2026 — the expected path, not a guarantee. Please confirm the treatment of any gift with your own tax preparer.</p>
</div>
</div>
</section>
</main>
'''
    return h + body + footer()


def page_404():
    h = head('Page not found | Holding Ground', 'This page does not exist. Head back to Holding Ground.', '/404.html', robots='noindex')
    body = f'''{strip()}{header('')}
<main id="main" class="lost">
<div class="wrap">
<p class="label">404</p>
<h1 class="d h-page">Nothing behind<br> <span class="acid">this door.</span></h1>
<p class="body lead">The page you were looking for isn't here. The rest of the site is.</p>
<div class="btns"><a class="btn btn-p" href="/">Go home</a><a class="btn btn-g" href="/give/">Give</a></div>
</div>
</main>
'''
    return h + body + footer()



# ============================================================ THANK YOU (Stripe after-payment page; not indexed)
def page_thanks():
    h = head('Thank you | Holding Ground', 'Thank you for giving to Holding Ground.', '/thank-you/', robots='noindex')
    share = 'mailto:?subject=Holding%20Ground%20%E2%80%94%20Durango&body=I%20gave%20to%20Holding%20Ground.%20Have%20a%20look%3A%20https%3A%2F%2Fholdinggroundproject.org%2Fgive%2F'
    body = f'''{strip()}{header('')}
<main id="main">
<section class="sec" aria-labelledby="thanks-title" style="border-bottom: 0">
<div class="wrap">
<p class="label">Received</p>
<h1 id="thanks-title" class="d h-page">Thank you.<br> <span class="acid">You put something on the table.</span></h1>
<p class="body lead">Stripe will email your receipt. Right now every dollar goes to Stage One: the federal filing, the board, insurance and financial controls. That groundwork is what lets us open the first doors properly.</p>
<p class="body small mute" style="margin-top: 20px">501(c)(3) application in progress · a gift today is not yet tax-deductible · <a href="/give/#tax-title" style="display: inline-block; padding-block: 6px">how your gift is treated</a></p>
</div>
</section>

<section class="sec" aria-labelledby="next-title">
<div class="wrap">
<h2 id="next-title" class="visually-hidden">What you can do next</h2>
<div class="ways">
<div class="cell"><h3 class="label">Tell me why</h3><p>If you're willing, reply and tell me why you gave. I'd like to hear it.</p><a class="more" href="mailto:{EMAIL}?subject=Why%20I%20gave">Write to me →</a></div>
<div class="cell"><h3 class="label">Pass it on</h3><p>This grows one neighbor at a time. Send someone the Give page.</p><a class="more" href="{share}">Send it to someone →</a></div>
</div>
<p class="sign" style="margin-top: 40px">— Benjamin Butler, President &amp; Founder</p>
</div>
</section>
</main>
'''
    return h + body + footer()


def build():
    os.makedirs(os.path.join(OUT, 'the-gap'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'give'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'thank-you'), exist_ok=True)
    pages = {'index.html': page_home(), 'the-gap/index.html': page_gap(), 'give/index.html': page_give(), 'thank-you/index.html': page_thanks(), '404.html': page_404()}
    for p, html in pages.items():
        open(os.path.join(OUT, p), 'w').write(html)
    shutil.copy(os.path.join(SRC, 'site.css'), os.path.join(OUT, 'assets', 'site.css'))
    shutil.copy(os.path.join(SRC, 'site.js'), os.path.join(OUT, 'assets', 'site.js'))
    print({p: len(h) for p, h in pages.items()})


if __name__ == '__main__':
    build()
