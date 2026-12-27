"""Build the machi product site from source/content.json.

Writes index.html (Japanese, with a language-aware redirect), one page per language,
404.html, robots.txt and sitemap.xml. Run: python3 source/build.py
"""
import html
import json
import pathlib

R = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((R / 'source/content.json').read_text())
BASE = 'https://akisui.github.io/machi-web/'
PRIVACY = 'https://akisui.github.io/machi-privacy/'
SUPPORT = 'https://github.com/Akisui/machi-web/issues'
LANGS = {'ja': '日本語', 'zh-Hans': '简体中文', 'zh-Hant-TW': '正體中文（台灣）', 'zh-Hant-HK': '繁體中文（香港）', 'en': 'English'}
SCREENS = ['calendar', 'wallet', 'search', 'archive']

# Demo figures for the year-in-review and ticket illustrations: the demo library's 2026,
# as the app shows it on 2026-12-15.
YEAR, LIVES, DAYS, VENUES, ARTISTS = 2026, 4, 4, 3, 9
MONTHLY = [0, 0, 0, 0, 1, 0, 0, 0, 2, 0, 0, 1]
DATES, ISSUED = '05.02–12.02', '2026.12.15'
SERIAL = f'No.{YEAR}-{LIVES:03d}-{DAYS:03d}'

ARROW = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHEVRON = '<svg class="chev" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHECK = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4.5 10.5l3.5 3.5 7.5-8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICONS = {
    'pen': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4z M13.5 6.5l4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    'sync': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 0 1-14 5.3M4 12a8 8 0 0 1 14-5.3M18 3v4h-4M6 21v-4h4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}


def esc(s):
    return html.escape(s)


def lines(s):
    """A title with authored line breaks: each line is kept together where it can be."""
    return ''.join(f'<span class="ln">{esc(x)}</span>' for x in s.split('\n'))


def barcode():
    """Bars printed from the ticket number, as the app does, so the code is the ticket's own."""
    data = SERIAL.encode()
    y, i, rects = 0, 0, []
    while y < 96:
        v = data[i % len(data)] + i * 31
        bar, gap = v % 3 + 1, (v // 3) % 2 + 1
        rects.append(f'<rect x="0" y="{y}" width="22" height="{min(bar, 96 - y)}"/>')
        y += bar + gap
        i += 1
    return f'<svg class="barcode" viewBox="0 0 22 96" preserveAspectRatio="none" aria-hidden="true">{"".join(rects)}</svg>'


def phone(src, alt, cls='', eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<div class="device phone {cls}"><div class="glass"><img src="{src}" width="880" height="1912" alt="{esc(alt)}" '
            f'{load} decoding="async"></div></div>')


def build(lang, root=False):
    c = C[lang]
    a = 'assets/' if root else '../assets/'
    shot = lambda n: f'{a}screens/{lang}-{n + 1:02d}-{SCREENS[n]}.jpg'
    alt = lambda n: f'{c["photoAlt"]} — {c["tabs"][n]}'
    # The TestFlight buttons stay visible but link nowhere for now.
    join = f'<a class="button" aria-disabled="true">{esc(c["join"])}{ARROW}</a>'
    options = ''.join(f'<option value="{k}"{" selected" if k == lang else ""}>{v}</option>' for k, v in LANGS.items())

    # Feature tour: one step per tab, with the phone that follows them on wide screens.
    tour_copy = [
        (c['calendarTitle'], c['calendarBody'], c['calendarFoot']),
        (c['walletTitle'], c['walletBody'], c['walletFoot']),
        (c['searchTitle'], c['searchBody'], c['searchFoot']),
        (c['archiveTitle'], c['archiveBody'], c['archiveFoot']),
    ]
    steps = ''.join(
        f'<article class="tour-step reveal" data-step="{i}"><p class="step-tag"><span>{i + 1:02d}</span>{esc(c["tabs"][i])}</p>'
        f'<h3>{lines(t)}</h3><p class="body">{esc(b)}</p>'
        f'<ul class="chips">{"".join("<li>" + esc(x.strip()) + "</li>" for x in f.split("/"))}</ul>'
        f'{phone(shot(i), alt(i), "tour-inline")}</article>'
        for i, (t, b, f) in enumerate(tour_copy))
    stage = ''.join(
        f'<img src="{shot(i)}" width="880" height="1912" alt="{esc(alt(i))}" loading="lazy" decoding="async" '
        f'data-shot="{i}"{" class=on" if i == 0 else " aria-hidden=true"}>' for i in range(4))
    dots = ''.join(f'<i{" class=on" if i == 0 else ""}></i>' for i in range(4))

    # Year in review: a few story pages, drawn the way the app draws them.
    m = c['recapMock']
    peak = max(MONTHLY)
    bars = ''.join(f'<span><i style="--h:{max(v / peak, .05):.2f}"{" class=peak" if v == peak else ""}></i><em>{i + 1}</em></span>'
                   for i, v in enumerate(MONTHLY))
    pages = [
        f'<p class="r-year">{YEAR}</p><p class="r-label">{esc(m[0])}</p>',
        f'<p class="r-label">{esc(m[1])}</p><p class="r-count">{LIVES}</p><p class="r-unit">{esc(m[2])}</p><p class="r-sub">{esc(m[3])}</p>',
        f'<p class="r-label">{esc(m[4])}</p><p class="r-peak">{esc(m[5])}</p><p class="r-sub">{esc(m[6])}</p><div class="r-bars">{bars}</div>',
        f'<p class="r-closing">{esc(c["dedication"])}</p><p class="r-sign">まち · {YEAR}</p>',
    ]
    story = ''.join(f'<div class="r-page{" on" if i == 0 else ""}">{p}</div>' for i, p in enumerate(pages))
    segments = ''.join('<i><b></b></i>' for _ in pages)

    # Annual ticket: holder's copy above the perforation, tear-off stub below.
    months = ''.join(f'<span{" class=zero" if v == 0 else ""}><b>{v}</b><i style="--h:{max(v / peak, .06):.2f}"></i><em>{i + 1}</em></span>'
                     for i, v in enumerate(MONTHLY))
    points = ''.join(f'<li><b>{esc(t)}</b><span>{esc(d)}</span></li>' for t, d in c['stubPoints'])

    sync_rows = ''.join(f'<li><span class="tick">{CHECK}</span>{esc(x)}</li>' for x in c['syncPills'])
    faq = ''.join(f'<details><summary>{esc(q)}{CHEVRON}</summary><p>{esc(ans)}</p></details>' for q, ans in c['faq'])

    alternates = ''.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{k}/">' for k in LANGS)
    redirect = '''<script>(function(){var s;try{s=localStorage.getItem('machi-site-language')}catch(e){}var all=['ja','zh-Hans','zh-Hant-TW','zh-Hant-HK','en'];var n=(navigator.language||'ja').toLowerCase();var l=all.indexOf(s)>-1?s:n.indexOf('zh')===0?(n.indexOf('hk')>-1||n.indexOf('mo')>-1?'zh-Hant-HK':n.indexOf('tw')>-1||n.indexOf('hant')>-1?'zh-Hant-TW':'zh-Hans'):n.indexOf('en')===0?'en':'ja';location.replace('./'+l+'/'+location.hash)})();</script>''' if root else ''
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'まち', 'alternateName': 'machi',
                     'operatingSystem': 'iOS 17.0 or later', 'applicationCategory': 'LifestyleApplication',
                     'description': c['description'], 'url': BASE + lang + '/', 'softwareVersion': '1.0',
                     'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}}, ensure_ascii=False)

    page = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f5f5f2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0d0d0f" media="(prefers-color-scheme: dark)">
<title>{esc(c['title'])}</title>
<meta name="description" content="{esc(c['description'])}">
<link rel="icon" href="{a}icon.png"><link rel="apple-touch-icon" href="{a}apple-touch-icon.png">
<link rel="canonical" href="{BASE}{lang}/">{alternates}<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website"><meta property="og:site_name" content="まち / machi"><meta property="og:title" content="{esc(c['title'])}"><meta property="og:description" content="{esc(c['description'])}"><meta property="og:url" content="{BASE}{lang}/"><meta property="og:image" content="{BASE}assets/social-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{a}style.css">
<script>document.documentElement.classList.add('js')</script>{redirect}
<script defer src="{a}site.js"></script>
<script type="application/ld+json">{ld}</script>
</head>
<body data-language="{lang}">
<a class="skip" href="#main">{esc(c['skip'])}</a>
<header class="bar"><div class="wrap bar-inner">
<a class="brand" href="#top"><picture><source srcset="{a}icon-dark.png" media="(prefers-color-scheme: dark)"><img src="{a}icon.png" width="32" height="32" alt=""></picture><span>まち</span><small>machi</small></a>
<nav class="bar-nav" aria-label="{esc(c['nav'][0])}"><a href="#features">{esc(c['nav'][0])}</a><a href="#support">{esc(c['nav'][1])}</a></nav>
<label class="lang"><span class="visually-hidden">{esc(c['language'])}</span><select id="language">{options}</select></label>
<a class="bar-cta" aria-disabled="true">TestFlight</a>
</div></header>
<main id="main">
<section class="hero" id="top"><div class="wrap hero-grid">
<div class="hero-copy">
<p class="beta"><i aria-hidden="true"></i>{esc(c['beta'])}</p>
<h1>{lines(c['hero'][0] + chr(10) + c['hero'][1])}</h1>
<p class="lede">{esc(c['intro'])}</p>
<div class="actions">{join}<a class="quiet" href="#features">{esc(c['explore'])}</a></div>
<p class="fine">{esc(c['compat'])}</p>
</div>
<div class="hero-visual">
<div class="halo" aria-hidden="true"></div>
<div class="hero-float" data-depth="-0.05">{phone(shot(0), alt(0), 'hero-phone', eager=True)}</div>
<div class="hero-chip" data-depth="0.08" aria-hidden="true"><span class="hc-band">ADMIT ONE</span><span class="hc-body"><b>{YEAR}</b><em>{LIVES} LIVES</em></span></div>
</div>
</div></section>

<section class="tour" id="features"><div class="wrap">
<header class="head reveal"><p class="kicker">{esc(c['sectionKicker'])}</p><h2>{lines(c['sectionTitle'])}</h2></header>
<div class="tour-grid">
<div class="tour-steps">{steps}</div>
<div class="tour-stage"><div class="tour-sticky"><div class="device phone stage-phone"><div class="glass"><div class="screen">{stage}</div></div></div><div class="tour-dots" aria-hidden="true">{dots}</div></div></div>
</div>
<p class="demo-note">{esc(c['demo'])}</p>
</div></section>

<section class="recap" id="recap"><div class="wrap recap-grid">
<div class="recap-copy reveal"><p class="kicker">{esc(c['recapKicker'])}</p><h2>{lines(c['recapTitle'])}</h2><p class="body">{esc(c['recapBody'])}</p>
<button class="playback" type="button" aria-pressed="false" data-pause="{esc(c['pause'])}" data-play="{esc(c['play'])}"><span class="pb-icon" aria-hidden="true"></span><span class="pb-label">{esc(c['pause'])}</span></button></div>
<div class="story-wrap reveal"><div class="device phone"><div class="glass"><div class="story" role="img" aria-label="{esc(c['recapAlt'])}">
<div class="story-bg" aria-hidden="true"></div>
<div class="story-top" aria-hidden="true"><div class="segments">{segments}</div><p>まち · LIVE REPLAY<span class="x"></span></p></div>
<div class="story-pages" aria-hidden="true">{story}</div>
</div></div></div></div>
</div></section>

<section class="stub" id="stub"><div class="wrap stub-grid">
<div class="ticket-wrap reveal"><div class="ticket" role="img" aria-label="{esc(c['ticketAlt'])}">
<div class="t-copy" aria-hidden="true">
<div class="t-face"><p class="t-top"><span>まち · LIVE ARCHIVE</span><span class="mono">{SERIAL}</span></p><p class="t-year">{YEAR}</p><p class="t-lives">{LIVES}<small>LIVES</small></p></div>
<div class="t-body">
<div class="t-fields"><p><small>DAYS</small>{DAYS}</p><p><small>VENUES</small>{VENUES}</p><p><small>ARTISTS</small>{ARTISTS}</p></div>
<p class="t-cap">MONTHLY</p><div class="t-months">{months}</div>
<p class="t-dedication">{esc(c['dedication'])}</p>
<p class="t-print"><span>ISSUED {ISSUED}</span><span>KEEP THIS PART</span></p>
</div></div>
<div class="t-stub" aria-hidden="true"><span class="t-admit">ADMIT ONE</span>
<div class="t-stubbody"><p class="t-top"><span>まち · LIVE ARCHIVE</span><span class="mono">{SERIAL}</span></p><p class="t-period">{YEAR}</p>
<div class="t-seats"><p><small>DATE</small>{DATES}</p><p><small>VENUES</small>{VENUES}</p><p class="fill"><small>LIVES</small>{LIVES}</p></div></div>{barcode()}</div>
</div></div>
<div class="stub-copy reveal"><p class="kicker">{esc(c['stubKicker'])}</p><h2>{lines(c['stubTitle'])}</h2><p class="body">{esc(c['stubBody'])}</p><ol class="stub-points">{points}</ol></div>
</div></section>

<section class="ipad" id="ipad"><div class="wrap">
<header class="head center reveal"><p class="kicker">{esc(c['ipadKicker'])}</p><h2>{lines(c['ipadTitle'])}</h2><p class="body">{esc(c['ipadBody'])}</p></header>
<div class="ipad-stage reveal">
<div class="device tablet"><div class="glass"><img src="{a}screens/{lang}-ipad-calendar.jpg" width="1200" height="1600" alt="{esc(c['photoAlt'])} — iPad · {esc(c['tabs'][0])}" loading="lazy" decoding="async"></div></div>
{phone(shot(2), alt(2), 'ipad-phone')}
</div>
</div></section>

<section class="more"><div class="wrap more-grid">
<article class="card reveal"><span class="glyph">{ICONS['pen']}</span><h2>{lines(c['personalTitle'])}</h2><p class="body">{esc(c['personalBody'])}</p></article>
<article class="card reveal"><span class="glyph">{ICONS['sync']}</span><h2>{lines(c['syncTitle'])}</h2><p class="body">{esc(c['syncBody'])}</p><ul class="group">{sync_rows}</ul></article>
</div></section>

<section class="start" id="download"><div class="wrap">
<div class="start-copy reveal"><picture><source srcset="{a}icon-dark.png" media="(prefers-color-scheme: dark)"><img class="app-icon" src="{a}icon.png" width="88" height="88" alt="" loading="lazy"></picture><p class="kicker">{esc(c['closingKicker'])}</p><h2>{lines(c['closingTitle'])}</h2><p class="body">{esc(c['closingBody'])}</p><div class="actions">{join}</div><p class="fine">{esc(c['beta'])} · {esc(c['version'])}</p><p class="fine">{esc(c['compat'])}</p></div>
</div></section>

<section class="support" id="support"><div class="wrap support-grid">
<div class="reveal"><h2>{esc(c['supportTitle'])}</h2><ul class="group links"><li><a href="{SUPPORT}">{esc(c['feedbackLink'])}<span class="ext" aria-hidden="true">↗</span></a></li><li><a href="{PRIVACY}#{lang}">{esc(c['privacy'])}<span class="ext" aria-hidden="true">↗</span></a></li></ul></div>
<div class="group faq reveal">{faq}</div>
</div></section>
</main>
<footer class="foot"><div class="wrap"><p class="foot-top"><span>© 2026 {esc(c['credit'])}</span><a href="{PRIVACY}#{lang}">{esc(c['privacy'])}</a><a href="{SUPPORT}">{esc(c['contact'])}</a></p><p class="data-note">{esc(c['dataNote'])}</p></div></footer>
</body>
</html>
'''
    out = R if root else R / lang
    out.mkdir(exist_ok=True)
    (out / 'index.html').write_text(page)


for lang in C:
    build(lang)
build('ja', True)

(R / '404.html').write_text('''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><title>まち — 404</title><style>
:root{color-scheme:light dark;--bg:#f5f5f2;--ink:#1d1d1f;--muted:#6e6e73;--accent:#c8243f}
@media(prefers-color-scheme:dark){:root{--bg:#0d0d0f;--ink:#f5f5f7;--muted:#a1a1a6;--accent:#ff6b81}}
body{margin:0;min-height:100vh;display:grid;place-items:center;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","PingFang SC",system-ui,sans-serif;text-align:center;padding:24px}
img{width:72px;height:72px;border-radius:17px}h1{font-size:28px;margin:20px 0 8px}p{color:var(--muted);margin:0 0 28px}
a{color:var(--accent);font-weight:600;text-decoration:none;border-radius:8px;padding:6px 10px}a:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
</style></head><body><main><img src="/machi-web/assets/icon.png" alt=""><h1>まち</h1><p>ページが見つかりません · Page not found</p><a href="/machi-web/">ホームへ · Home →</a></main></body></html>
''')
(R / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + BASE + 'sitemap.xml\n')
(R / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(
    '<url><loc>' + BASE + l + '/</loc>' + ''.join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{BASE}{k}/"/>' for k in LANGS) + '</url>\n' for l in C) + '</urlset>\n')
(R / '.nojekyll').touch()
print('Generated five localized pages and the language-aware entry.')
