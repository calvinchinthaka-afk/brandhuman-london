#!/usr/bin/env python3
"""Builds the Brand Human site. Run:  python3 _src/build.py
Shared header, footer, prices and schema live here. Page copy lives in content.py and policies.py.
"""
import hashlib, html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import content as C
import policies as P

SITE = 'https://brandhuman.london'
EMAIL = 'hello@brandhuman.london'
INSTA = 'https://www.instagram.com/brandhuman.london/'
FORM_ENDPOINT = ''  # Paste a Formspree URL here (https://formspree.io/f/xxxx) and rebuild to send enquiries directly
TODAY = date.today().isoformat()
DIMS = json.load(open(os.path.join(HERE, 'dims.json')))
VER = TODAY.replace('-', '') + 'k'
PAGES = []
# Published and updated dates. 'updated' only moves when the words on a page really change.
DATES_FILE = os.path.join(HERE, 'dates.json')
DATES = json.load(open(DATES_FILE)) if os.path.exists(DATES_FILE) else {}


def dates(path, content):
    h = hashlib.sha256(re.sub(r'\s+', ' ', strip(content)).encode()).hexdigest()[:16]
    d = DATES.setdefault(path, {'published': TODAY, 'updated': TODAY, 'hash': h})
    if d['hash'] != h:
        d.update(updated=TODAY, hash=h)
    return d


def nice(iso):
    y, m, d = map(int, iso.split('-'))
    return f'{d} {date(y, m, d):%B} {y}'

def pic(name, alt, sizes='100vw', cls='', eager=False):
    if name.startswith('team-'):
        cls = (cls + (' show' if name == 'team-sofa' else ' top')).strip()  # keep heads in frame
    if name == 'summit-panel-pink':
        cls = 'left'  # keep the whole BLS 26 sign in view
    w, h = DIMS[name]
    src = ', '.join(f'/assets/img/{name}-{x}.webp {min(x, w)}w' for x in (640, 1200, 1500, 2000)
                    if os.path.exists(os.path.join(ROOT, 'assets/img', f'{name}-{x}.webp')))
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ''
    return (f'<picture{c}><source type="image/webp" srcset="{src}" sizes="{sizes}">'
            f'<img src="/assets/img/{name}.jpg" width="{w}" height="{h}" alt="{html.escape(alt)}" {load}></picture>')


def faq_html(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + '</div>'


def strip(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s))


ORG = {
    '@type': 'Organization', '@id': SITE + '/#org', 'name': 'Brand Human', 'url': SITE + '/',
    'logo': SITE + '/assets/logo.png', 'image': SITE + '/assets/og.jpg', 'email': EMAIL,
    'description': C.ONE_LINE, 'sameAs': [INSTA],
    'areaServed': [{'@type': 'City', 'name': 'London'}, {'@type': 'Country', 'name': 'United Kingdom'}],
    'knowsAbout': ['B2B content', 'Corporate photography', 'Corporate headshots', 'Corporate video production', 'Brand identity', 'LinkedIn content', 'Event photography', 'Content strategy'],
}


def page(path, title, desc, body, crumbs=(), faqs=(), extra=(), home=False, noindex=False, cta=True, img='og', article=None):
    url = SITE + ('/' if path == 'index' else '/' + path)
    d = dates(path, title + desc + body)
    body = body.replace('{PUBLISHED}', f'<time datetime="{d["published"]}">{nice(d["published"])}</time>').replace('{UPDATED}', f'<time datetime="{d["updated"]}">{nice(d["updated"])}</time>')
    graph = [ORG, {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': 'Brand Human', 'publisher': {'@id': SITE + '/#org'}, 'inLanguage': 'en-GB'},
             {'@type': 'WebPage', '@id': url, 'url': url, 'name': title, 'description': desc, 'isPartOf': {'@id': SITE + '/#site'}, 'datePublished': d['published'], 'dateModified': d['updated'], 'inLanguage': 'en-GB'}]
    trail = ''
    if crumbs:
        full = [('Home', '/')] + list(crumbs)
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + (u or '/' + path)} for i, (n, u) in enumerate(full)]})
        trail = '<nav class="crumbs wrap" aria-label="Breadcrumb">' + ' / '.join(
            f'<a href="{u}">{n}</a>' if u else f'<span aria-current="page">{n}</span>' for n, u in full) + '</nav>'
    if faqs:
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in faqs]})
    if article:
        graph.append({'@type': 'Article', 'mainEntityOfPage': {'@id': url}, 'datePublished': d['published'], 'dateModified': d['updated'], 'inLanguage': 'en-GB',
                      'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'}, **article})
    graph += list(extra)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    nav = ''.join(f'<li><a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if u == "/" + path else ""}>{n}</a></li>'
                  for n, u in [('Work', '/work'), ('Services', '/services'), ('Pricing', '/pricing'), ('About', '/about')])
    end = '' if not cta else f'''
<section class="cta"><div class="wrap">
<h2>Bring us the idea. Or just the problem.</h2>
<div class="actions"><a class="btn" href="/contact">Start a project</a><a class="btn line" href="/pricing">See prices</a></div>
</div></section>'''
    ogalt = 'Brand Human, a B2B content agency in London' if img == 'og' else title.split(' | ')[0]
    ogimg = f'{SITE}/assets/og.jpg' if img == 'og' else f'{SITE}/assets/img/{img}.jpg'
    seo = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">\n<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">'
    svc = ''.join(f'<li><a href="/{s["slug"]}">{s["name"]}</a></li>' for s in C.SERVICES)
    out = f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{seo}
<meta property="og:type" content="{'article' if article else 'website'}">
<meta property="og:site_name" content="Brand Human">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogimg}">
<meta property="og:image:alt" content="{html.escape(ogalt)}">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{'#000000' if home else '#eceef2'}">
<link rel="icon" href="/favicon.ico?v={VER}" sizes="16x16 32x32 48x48">
<link rel="icon" href="/assets/icon-192.png?v={VER}" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v={VER}">
<link rel="preload" href="/assets/fonts/funnel-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/funnel-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/style.css?v={VER}">
<script type="application/ld+json">{ld}</script>
<noscript><style>.menu-btn{{display:none!important}}.bar{{flex-wrap:wrap}}.nav{{display:flex!important;flex-wrap:wrap}}</style></noscript>
</head>
<body{'' if home else ' class="inner"'}>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="bar">
<a class="logo" href="/" aria-label="Brand Human, home"><img src="/assets/logo-plain.svg?v={VER}" alt="Brand Human" width="146" height="19"></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
<nav aria-label="Main"><ul class="nav" id="nav">{nav}<li><a class="btn" href="/contact">Start a project</a></li></ul></nav>
</div></header>
<main id="main">
{trail}{body}{end}
</main>
<footer class="site-footer"><div class="wrap">
<div class="foot">
<div><a class="logo" href="/" aria-label="Brand Human, home"><img src="/assets/logo-main.svg?v={VER}" alt="Brand Human" width="272" height="46" loading="lazy"></a>
<p>An independent B2B content agency in London. We develop the idea, make it, and get it seen.</p></div>
<div><h2>Services</h2><ul>{svc}</ul></div>
<div><h2>Agency</h2><ul><li><a href="/work">Work</a></li><li><a href="/pricing">Pricing</a></li><li><a href="/about">About</a></li><li><a href="/faq">Questions</a></li><li><a href="/contact">Contact</a></li></ul></div>
<div><h2>The small print</h2><ul><li><a href="/terms">Terms</a></li><li><a href="/privacy">Privacy</a></li><li><a href="/privacy#cookies">Cookies</a></li><li><a href="/accessibility">Accessibility</a></li><li><a href="/image-and-ai-policy">Image and AI use</a></li><li><a href="/sustainability">Sustainability</a></li><li><a href="/suppliers">Supplier information</a></li><li><a href="/policies">All policies</a></li></ul></div>
</div>
<div class="base"><span>© {date.today().year} Brand Human, London</span><span><a href="mailto:{EMAIL}">{EMAIL}</a></span><span><a href="{INSTA}" rel="noopener">Instagram</a></span></div>
</div></footer>
<script src="/js/main.js?v={VER}" defer></script>
</body>
</html>
'''
    fp = os.path.join(ROOT, path + '.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(out)
    if not noindex:
        PAGES.append((url, title, desc, d['updated']))


def crumb_hero(h1, lede, actions=''):
    return f'<div class="page-hero wrap"><h1>{h1}</h1><p class="lede">{lede}</p>{actions}</div>'


def case_card(c, wide=False, eager=False, h='h3'):
    return (f'<a class="case{" wide" if wide else ""}" href="/projects/{c["slug"]}"><div class="pic">'
            f'{pic(c["cover"], c["cover_alt"], "(max-width:960px) 100vw, 58vw", eager=eager)}</div>'
            f'<{h}>{c["name"]}</{h}><p>{c["line"]}</p></a>')


def cases_grid(cs, h='h3'):
    pattern = [True, False, False, True]
    return '<div class="work">' + ''.join(case_card(c, pattern[i % 4], h=h) for i, c in enumerate(cs)) + '</div>'


def service_rows():
    rows = ''.join(f'<li><a href="/{s["slug"]}"><b>{s["name"]}</b><span>{s["row"]}</span></a></li>' for s in C.SERVICES)
    look = ''.join(f'<div{" class=" + chr(34) + "on" + chr(34) if i == 0 else ""}>{pic(s["img"], "", "(max-width:960px) 1px, 66vw")}<p>{s["row"]}</p></div>' for i, s in enumerate(C.SERVICES))
    return f'<div class="index"><ul class="rows">{rows}</ul><div class="look" aria-hidden="true">{look}</div></div>'


def price_cards(cards):
    out = '<div class="prices">'
    for c in cards:
        out += (f'<div class="price{" on" if c.get("on") else ""}"><h3>{c["name"]}</h3><p class="big">{c["price"]}</p><p>{c["unit"]}</p><ul>'
                + ''.join(f'<li>{x}</li>' for x in c['items']) + f'</ul><a class="btn" href="/contact?service={c["service"].replace(" ", "%20")}">Ask about this</a></div>')
    return out + '</div>'


# Home
home = f'''
<div class="hero">{pic('growth-lounge', 'A guest in a pink shirt and pale jacket listens at an evening event, framed by out-of-focus people', 'max(100vw, 150vh)', eager=True)}<div class="wrap">
<p class="slogan">Business is people. Show them.</p>
<div class="hero-row"><div><h1>Corporate video and photography in London</h1><p class="lede">We’re a small B2B agency. We develop your idea, make it and get it seen.</p></div>
<div class="actions"><a class="btn" href="/contact">Start a project</a><a class="btn line" href="/work">See the work</a></div></div></div>
</div>
<section><div class="wrap"><p class="names">Our crew has filmed and photographed for Business Leader, RBC Wealth Management and Growth Partner.</p></div></section>
<section class="flush"><div class="wrap">
<div class="head"><h2>One small agency, from first thought to final post</h2><p>Most growing companies juggle a strategist, a photographer, a video team and someone to post it all. You brief us once and we carry it through.</p></div>
<div class="method">
<div>{pic('growth-talk', 'Two men deep in conversation at a business event', '(max-width:600px) 100vw, 50vw')}<h3 class="big">Idea</h3><p>We find the thing worth saying. You leave with a clear angle, a message people can repeat, and a plan for where it will live.</p></div>
<div>{pic('studio-camera', 'A camera filming an interview in front of a branded backdrop', '(max-width:960px) 100vw, 33vw')}<h3 class="big">Make</h3><p>We shoot photos and film together, so one day in your diary gives you a library of content that looks like one brand.</p></div>
<div>{pic('growth-overhead', 'Guests at an awards night seen from above, gathered in front of a screen', '(max-width:600px) 100vw, 74vw')}<h3 class="big">Share</h3><p>We cut it for each channel, caption it, schedule it and, if you want, post it for you. Good work that nobody sees is a waste of money.</p></div>
</div></div></section>
<section class="pale"><div class="wrap"><div class="head"><h2>Recent work</h2><p>Summits, awards nights, masterclasses and the people who run them.</p></div>{cases_grid(C.CASES)}</div></section>
<section class="dark"><div class="wrap"><div class="head"><h2>What you can hire us for</h2><p>Take one piece or the whole lot.</p></div>{service_rows()}</div></section>
<section><div class="wrap"><div class="head"><h2>Built for companies without a big marketing team</h2></div>
<div class="cols">
<div><h3>Startups</h3><p>You’re raising, hiring or launching, and the website still has placeholder photos. We’ll get you looking like the company you’re about to become.</p></div>
<div><h3>SMEs</h3><p>You’ve grown on reputation, and your content hasn’t kept up. We’ll show the people, the work and the proof, on a budget you can plan for.</p></div>
<div><h3>Marketing teams of one</h3><p>You have the plan and no pair of hands to make it. We’ll be your crew, your editor and your second opinion.</p></div>
</div></div></section>
<section class="flush"><div class="wrap split">{pic('studio-interview', 'An interview being filmed against a branded backdrop, seen from behind the camera and lights', '(max-width:960px) 100vw, 50vw', 'tall')}
<div><h2>Prices you can see before you call</h2><p class="lede">Photography starts at £1,200, videography at £2,250 and content creation at £1,200.</p><p>Every project gets a written quote before you commit to anything.</p><div class="actions"><a class="btn" href="/pricing">See prices</a></div></div></div></section>
<section class="pale"><div class="wrap"><div class="head"><h2>Good questions</h2></div>{faq_html(C.HOME_FAQ)}</div></section>
'''
page('index', 'Corporate Videographer and Photographer London | Brand Human', C.META_HOME, home, faqs=C.HOME_FAQ, home=True)

# Services hub
page('services', 'B2B Content Services in London | Brand Human',
     'Corporate photography, headshots, corporate video, event coverage, branding, social media and creative ideas from one small B2B agency in London.',
     crumb_hero('Content services for growing B2B companies', 'Seven services, one team and one plan. Start with whichever solves today’s problem, and add the rest when you need it.')
     + f'<section class="dark"><div class="wrap">{service_rows()}</div></section>'
     + f'''<section><div class="wrap"><div class="head"><h2>How a project runs</h2></div><div class="cols">
<div><h3>First, we talk</h3><p>Tell us what the business needs to happen. We’ll ask who has to see it and what they should do next, then send a written quote.</p></div>
<div><h3>Then we plan and shoot</h3><p>You approve the idea, the shot list and the schedule before anyone picks up a camera. On the day you have one lead to talk to.</p></div>
<div><h3>Then it goes to work</h3><p>You get finished files sized for each channel, up to three rounds of changes, and a posting plan if you’ve asked for one.</p></div>
</div></div></section>''', [('Services', None)])

# Service pages
for s in C.SERVICES:
    faqs = s['faq']
    case = next(c for c in C.CASES if c['slug'] == s['case'])
    ld = {'@type': 'Service', 'name': s['name'], 'serviceType': s['type'], 'url': f'{SITE}/{s["slug"]}', 'description': s['desc'],
          'provider': {'@id': SITE + '/#org'}, 'areaServed': {'@type': 'City', 'name': 'London'}}
    if s.get('from'):
        ld['offers'] = {'@type': 'Offer', 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': s['from'], 'priceCurrency': 'GBP'}, 'url': SITE + '/pricing'}
    price_link = '<a class="btn" href="/pricing">See prices</a>' if s.get('from') else f'<a class="btn" href="/contact?service={s["name"].replace(" ", "%20")}">Ask for a quote</a>'
    body = (crumb_hero(s['h1'], s['lede'], f'<div class="actions"><a class="btn" href="/contact?service={s["name"].replace(" ", "%20").replace("&amp;", "%26")}">Get a quote</a></div>')
            + ('<div class="wrap bleed trio">' + ''.join(pic(n, a, '33vw', eager=True) for n, a in s['trio']) + '</div>' if s.get('trio') else f'<div class="wrap bleed">{pic(s["img"], s["alt"], "100vw", eager=True)}</div>')
            + f'<section><div class="wrap split" style="align-items:start"><div><h2>{s["what_h"]}</h2>' + ''.join(f'<p>{p}</p>' for p in s['what'])
            + '</div><ul class="ticks">' + ''.join(f'<li><strong>{a}.</strong> {b[0].upper() + b[1:]}</li>' for a, b in s['list']) + '</ul></div></section>'
            + f'<section class="flush"><div class="wrap head" style="margin-bottom:0"><h2>{s["price_h"]}</h2><div><p>{s["price"]}</p><div class="actions" style="margin-top:22px">{price_link}</div></div></div></section>'
            + f'<section><div class="wrap"><div class="head"><h2>Seen in action</h2></div><div class="work">{case_card(case, True)}<div class="case" style="align-self:end"><p class="lede">{case["why"]}</p></div></div></div></section>'
            + f'<section class="pale"><div class="wrap"><div class="head"><h2>Questions we get asked</h2></div>{faq_html(faqs)}</div></section>')
    page(s['slug'], s['title'], s['desc'], body, [('Services', '/services'), (s['name'], None)], faqs, [ld], img=s['img'])

# Work
page('work', 'Our Work: Corporate Events, Portraits and Film | Brand Human',
     'Case studies from Brand Human: the Business Leader Summit, Growth 500 at Sky Garden, Growth Partner team portraits and an RBC Wealth Management event.',
     crumb_hero('Our work: real rooms, real people', 'Four projects, with the brief, how the day ran and what the client got.')
     + f'<section style="padding-top:0"><div class="wrap">{cases_grid(C.CASES, "h2")}</div></section>', [('Work', None)])

for i, c in enumerate(C.CASES):
    nxt = C.CASES[(i + 1) % len(C.CASES)]
    gal = ''.join(pic(n, a, ('50vw' if 'half' in g else '(max-width:600px) 100vw, ' + {'g12': '100vw', 'g8': '67vw', 'g7': '59vw', 'g5': '62vw', 'g4': '34vw'}.get(g, '50vw')), g) for n, a, g in c['gallery'])
    body = (crumb_hero(c['h1'], c['lede'], '<p class="byline">By Brand Human. Published {PUBLISHED}. Updated {UPDATED}.</p>')
            + f'<div class="wrap bleed">{pic(c["hero"], c["hero_alt"], "100vw", eager=True)}</div>'
            + f'<section class="tight"><div class="wrap split answer"><h2>{c["q"]}</h2><p class="lede">{c["a"]}</p></div></section>'
            + '<section class="tight flush"><div class="wrap"><dl class="facts">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in c['facts']) + '</dl></div></section>'
            + '<section style="padding-top:0"><div class="wrap split" style="align-items:start"><div class="prose">' + c['story'] + '</div>'
            + f'<div><h3 style="margin-bottom:14px">What the client got</h3><ul class="ticks">' + ''.join(f'<li>{x}</li>' for x in c['got']) + '</ul></div></div></section>'
            + f'<section style="padding-top:0"><div class="wrap"><div class="gallery">{gal}</div></div></section>'
            + f'<section class="pale"><div class="wrap"><div class="head"><h2>Questions people ask</h2></div>{faq_html(c["faq"])}</div></section>'
            + f'<section class="pale"><div class="wrap"><div class="head"><h2>Next project</h2></div><div class="work">{case_card(nxt, True)}</div></div></section>')
    links = ' and '.join(f'<a href="/{x}">{n}</a>' for x, n in c['see'])
    body += f'<section class="pale"><div class="wrap"><p class="lede">Planning something similar? See {links}.</p></div></section>'
    page('projects/' + c['slug'], c['title'], c['desc'], body, [('Work', '/work'), (c['name'], None)], [(c['q'], c['a'])] + c['faq'], img=c['hero'],
         article={'headline': c['h1'], 'description': c['desc'], 'image': f'{SITE}/assets/img/{c["hero"]}.jpg'})

# Pricing
page('pricing', 'B2B Photography, Video and Content Prices | Brand Human',
     'Corporate photography from £1,200, videography from £2,250 and content creation from £1,200. Clear starting prices from a small B2B agency in London.',
     crumb_hero('Clear prices, before the call', 'These are our starting prices. Your quote is fixed in writing before you book, and it lists exactly what you’ll receive.')
     + f'<section style="padding-top:0"><div class="wrap"><div class="head"><h2>Three places to start</h2><p>Planning, shooting and editing are included, with up to three rounds of changes.</p></div>{price_cards(C.PRICES)}</div></section>'
     + f'''<section class="dark"><div class="wrap split"><div><h2>Ideas and branding</h2></div><div><p class="lede">Creative direction, messaging and brand identity are quoted for each project, because a new founder and a 200-person company need very different things.</p><div class="actions"><a class="btn" href="/contact?service=Creative%20ideas">Ask for a quote</a></div></div></div></section>'''
     + f'<section class="pale"><div class="wrap"><div class="head"><h2>About the money</h2></div>{faq_html(C.PRICE_FAQ)}</div></section>',
     [('Pricing', None)], C.PRICE_FAQ)

# About
page('about', 'About Brand Human | Independent B2B Agency, London', 'Brand Human is a small independent agency in London. We make ideas, photography, film, branding and social content that feels human for B2B companies.',
     crumb_hero('About Brand Human', 'Small on purpose. Brand Human is an independent agency in London. We make B2B content that looks and sounds like it came from people, because it did.')
     + f'<div class="wrap bleed">{pic("monitor", "A camera monitor showing an interview being recorded against a branded backdrop", "100vw", eager=True)}</div>'
     + f'''<section><div class="wrap split" style="align-items:start"><div><h2>Why “human”?</h2></div><div class="prose">
<p>Businesses buy from people they trust. Yet so much corporate content hides them behind stock photos, jargon and a stiff handshake.</p>
<p>We do the opposite. We point the camera at the people who do the work, ask better questions, and light them the way a magazine would.</p>
<p>The result is still professional. It just feels like someone is there.</p></div></div></section>
<section class="dark"><div class="wrap"><div class="head"><h2>How we’re set up</h2></div><div class="cols">
<div><h3>One lead per project</h3><p>The person who plans your project is there on the day and answers your emails afterwards.</p></div>
<div><h3>A crew that fits</h3><p>We keep the core small and bring in the camera, sound, design and editing people each job needs. You don’t pay for a big office.</p></div>
<div><h3>Photo and film together</h3><p>We plan both from the start, so your stills, main film and social clips share one look and usually one day.</p></div>
</div></div></section>
<section><div class="wrap split">{pic('team-sofa', 'The Growth Partner team photographed together on and around a red velvet sofa', '(max-width:960px) 100vw, 50vw')}
<div><h2>What we care about</h2><ul class="ticks"><li><strong>Honesty.</strong> We’ll say so if a project doesn’t need us, or doesn’t need all of what you’ve asked for.</li><li><strong>Calm.</strong> Most people dislike being photographed. We’re good with them.</li><li><strong>Fairness.</strong> We pay crew fairly and on time.</li><li><strong>Care.</strong> Your files, plans and unreleased news stay private.</li></ul><p style="margin-top:22px">It’s all written down in <a href="/policies">our policies</a>.</p></div></div></section>''',
     [('About', None)], extra=[{'@type': 'AboutPage', 'url': SITE + '/about', 'about': {'@id': SITE + '/#org'}}])

# FAQ
allfaq = C.MORE_FAQ
page('faq', 'Questions About Hiring a B2B Content Agency | Brand Human', 'Straight answers on cost, timings, usage rights, revisions, confidentiality and what to send when you hire Brand Human for B2B content in London.',
     crumb_hero('Questions about working with us', 'For costs, see <a href="/pricing">our prices</a>. If your question isn’t here, <a href="/contact">ask us</a> and we’ll reply within one working day.') + f'<section style="padding-top:0"><div class="wrap">{faq_html(allfaq)}</div></section>', [('Questions', None)], allfaq)

# Contact
opts = ''.join(f'<option>{o}</option>' for o in [strip(s['name']) for s in C.SERVICES] + ['Not sure yet'])
page('contact', 'Contact Brand Human | Start a B2B Content Project', 'Tell Brand Human about your photography, video, branding or social media project. We reply within one working day with next steps and a written quote.',
     crumb_hero('Contact us about your project', 'A few lines is plenty. We reply within one working day.')
     + f'''<section style="padding-top:0"><div class="wrap contact">
<form class="form" id="enquiry" data-endpoint="{FORM_ENDPOINT}" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate>
<div class="field"><label for="name">Name</label><input id="name" name="name" autocomplete="name" required></div>
<div class="field"><label for="company">Company (optional)</label><input id="company" name="company" autocomplete="organization"></div>
<div class="field"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="service">What do you need?</label><select id="service" name="service">{opts}</select></div>
<div class="field"><label for="date">Date (if you have one)</label><input id="date" name="date" type="date"></div>
<div class="field"><label for="budget">Budget</label><select id="budget" name="budget"><option>Not sure yet</option><option>£1,200 to £2,500</option><option>£2,500 to £5,000</option><option>£5,000 to £10,000</option><option>Over £10,000</option></select></div>
<div class="field full"><label for="message">About the project</label><textarea id="message" name="message" required></textarea></div>
<div class="hp" aria-hidden="true"><input name="_gotcha" tabindex="-1" autocomplete="off" aria-label="Leave empty"></div>
<div class="actions full"><button class="btn" type="submit">{'Send enquiry' if FORM_ENDPOINT else 'Email us this brief'}</button><button class="btn line" type="button" id="copy">Copy the brief</button></div>
<p class="status full" id="form-status" role="status" aria-live="polite"></p>
<p class="full soft">{'We' if FORM_ENDPOINT else 'This opens your own email app with the brief filled in, so you can check it before you send it. We'} only use your details to reply. See our <a href="/privacy">privacy policy</a>.</p>
</form>
<div class="side">
<div><h2>Email</h2><a class="mail" href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><h2>Useful to include</h2><p>The date and place, who the content is for, where it will be used, and your deadline.</p></div>
<div><h2>Under NDA?</h2><p>Say so in your first message and leave out the details. We’ll sign before you share anything.</p></div>
<div><h2>Where we work</h2><p>London, and across the UK by arrangement.</p></div>
</div></div></section>''', [('Contact', None)], cta=False, extra=[{'@type': 'ContactPage', 'url': SITE + '/contact', 'about': {'@id': SITE + '/#org'}}])

# Policies and text pages
def text_page(path, title, desc, h1, lede, sections, name):
    toc = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in sections)
    prose = ''.join(f'<h2 id="{i}">{t}</h2>{b}' for i, t, b in sections)
    page(path, title, desc, crumb_hero(h1, lede) + f'<section style="padding-top:0"><div class="wrap with-toc"><nav aria-label="On this page"><ul class="toc">{toc}</ul></nav><div class="prose">{prose}</div></div></section>', [(name, None)], cta=False)

text_page('terms', 'Terms of Business | Brand Human', 'Brand Human’s terms for photography, video, branding and social media: booking, payment, cancellation, revisions, usage rights and confidentiality.', 'Terms of business', f'Written to be read. Last updated {P.UPDATED}.', P.TERMS, 'Terms')
text_page('privacy', 'Privacy and Cookies | Brand Human', 'What personal data Brand Human collects, why we use it, how long we keep it and your rights under UK data protection law. This website sets no cookies.', 'Privacy and cookies', f'This website sets no cookies and runs no trackers. Last updated {P.UPDATED}.', P.PRIVACY, 'Privacy and cookies')
text_page('policies', 'Company Policies for Clients and Procurement | Brand Human', 'Brand Human’s policies on health and safety, equality, risk assessments, safeguarding, data security, AI, insurance, modern slavery and complaints.', 'Our policies, in writing', f'The policies that clients and procurement teams ask for, all in one place. Last updated {P.UPDATED}.', P.POLICIES, 'Policies')
text_page('accessibility', 'Accessibility | Brand Human', 'How Brand Human makes its website and its content accessible, what we test for, and how to tell us if something on the site or a shoot doesn’t work for you.', 'Accessibility', f'We want everyone to be able to use this site and our work. Last updated {P.UPDATED}.', P.ACCESS, 'Accessibility')

text_page('image-and-ai-policy', 'Image and AI Policy | Brand Human', 'Who owns Brand Human’s photographs and films, what you can share, what needs a licence, how to have a picture removed, and how we use AI in our work.', 'Image and AI policy', f'What you can do with our pictures, and what we do with AI. Last updated {P.UPDATED}.', P.IMAGES, 'Image and AI policy')
text_page('sustainability', 'Sustainability Statement | Brand Human', 'What Brand Human does to lower the impact of photo and video shoots, how we treat people, how we run the business, and what we haven’t done yet.', 'Sustainability statement', f'What we do now, and what we don’t. Last updated {P.UPDATED}.', P.GREEN, 'Sustainability')
text_page('suppliers', 'Supplier Information for Procurement Teams | Brand Human', 'Setting up Brand Human as a supplier: business details, how to buy, VAT, insurance, policies to download and the documents we can send for your forms.', 'Supplier information', f'For anyone who needs to add us to their supplier list. Last updated {P.UPDATED}.', P.SUPPLIER, 'Supplier information')

page('404', 'Page not found | Brand Human', 'That page doesn’t exist.', crumb_hero('That page isn’t here', 'It may have moved, or the link may be wrong.', '<div class="actions"><a class="btn" href="/">Go to the home page</a><a class="btn line" href="/work">See the work</a></div>') , noindex=True, cta=False)

# The old case-study template was public, so keep its address working
open(os.path.join(ROOT, 'project.html'), 'w').write('<!doctype html><html lang="en-GB"><meta charset="utf-8"><title>Moved | Brand Human</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/work"><p><a href="/work">This page has moved to Work</a></p></html>\n')

# Discovery files
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n' for u, _, _, m in PAGES) + '</urlset>\n')
bots = ['Googlebot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot', 'Applebot-Extended', 'Bingbot', 'CCBot', 'meta-externalagent', 'Amazonbot', 'DuckAssistBot', 'MistralAI-User']
open(os.path.join(ROOT, 'robots.txt'), 'w').write('# Search engines and AI assistants are welcome.\nUser-agent: *\nAllow: /\n\n' + '\n'.join('User-agent: ' + b for b in bots) + f'\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')

L = [f'# Brand Human\n\n> {C.ONE_LINE}\n', f'Website: {SITE}\nEmail: {EMAIL}\nInstagram: {INSTA}\nArea: London, and across the UK by arrangement\nClients: startups, SMEs and in-house marketing teams\nReply time: within one working day\nLast updated: {max(p[3] for p in PAGES)}\n', '## Services\n']
L += [f'- [{strip(s["name"])}]({SITE}/{s["slug"]}): {s["desc"]}' for s in C.SERVICES]
L += ['\n## Starting prices (GBP)\n']
for label, cards in (('Starting price', C.PRICES),):
    L += [f'- {strip(c["name"])}: {strip(c["price"])}, {strip(c["unit"])}. {"; ".join(strip(x) for x in c["items"])}.' for c in cards]
L += ['- Creative ideas and branding: quoted per project.', '- Every project gets a written quote before booking.', '\n## Case studies\n']
L += [f'- [{c["name"]}]({SITE}/projects/{c["slug"]}): {c["desc"]}' for c in C.CASES]
L += ['\n## Common questions\n'] + [f'### {strip(q)}\n\n{strip(a)}\n' for q, a in C.HOME_FAQ + C.MORE_FAQ + C.PRICE_FAQ]
L += ['## Policies and contact\n'] + [f'- [{t.split(" | ")[0]}]({u}): {d}' for u, t, d, _ in PAGES if any(u.endswith(x) for x in ('/terms', '/privacy', '/policies', '/image-and-ai-policy', '/sustainability', '/suppliers', '/accessibility', '/contact', '/pricing', '/about'))]
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
json.dump(DATES, open(DATES_FILE, 'w'), indent=1)
print(len(PAGES), 'pages built')
