#!/usr/bin/env python3
"""Builds every page of joshsfinance.com. Edit the text here, then run: python3 scripts/build.py
Headlines come from data/news.json, which scripts/news.py refreshes every hour."""
import html, json, os, re
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://joshsfinance.com'
EDITED = '2026-12-29'                 # change when you edit page text (used by Google)
EDITED_TXT = 'December 29, 2026'
SUBS = '64,000+'                      # YouTube subscribers
EMAIL = 'josh@joshsfinance.com'
SKOOL = 'https://www.skool.com/beforethetrade-6948/about'
PREMIUM = 'https://www.skool.com/beforethetrade-2573/about'
AISKOOL = 'https://www.skool.com/beforetheai-6063/about'
AIPREMIUM = 'https://www.skool.com/beforetheai-7069/about'
AICOURSE = 'https://beforetheai.com/?src=jfsite#join'
SOCIAL = [
 ('YouTube', 'https://www.youtube.com/@JoshsFinance', '@JoshsFinance', 'Full breakdowns of crypto and stocks'),
 ('X', 'https://x.com/joshs_finance', '@joshs_finance', 'Market posts through the day'),
 ('Instagram', 'https://www.instagram.com/joshs_finance', '@joshs_finance', 'Reels and quick takes'),
 ('TikTok', 'https://www.tiktok.com/@joshs_finance', '@joshs_finance', 'Short market clips'),
 ('Facebook', 'https://www.facebook.com/JoshsFinance', 'JoshsFinance', 'Posts and Reels'),
]
OUT = 'target="_blank" rel="noopener"'
e = lambda s: html.escape(str(s), quote=True)
NEWS = json.load(open(f'{ROOT}/data/news.json')) if os.path.exists(f'{ROOT}/data/news.json') else {'updated': None, 'items': []}

# ---------- shared pieces ----------
NAV = [('/courses/', 'Courses'), ('/about/', 'About'), ('/news/', 'News'), ('/markets/', 'Prices'), ('/ai/', 'AI'), ('/newsletter/', 'Newsletter'), ('/contact/', 'Contact')]
CSP = ("default-src 'none'; script-src 'self' https://challenges.cloudflare.com https://s3.tradingview.com https://www.googletagmanager.com; style-src 'self' 'unsafe-inline'; font-src 'self'; "
       "img-src 'self' data: https://i.ytimg.com https://*.google-analytics.com https://*.googletagmanager.com https://*.tradingview.com; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com https://api.alternative.me https://api.coinbase.com https://beforetheai-signup.superflyjoshua.workers.dev; "
       "frame-src https://challenges.cloudflare.com https://*.tradingview.com https://*.tradingview-widget.com https://www.youtube-nocookie.com; base-uri 'none'; form-action 'none'; upgrade-insecure-requests")
ORG = {'@type': 'Organization', '@id': SITE + '/#org', 'name': "Josh's Finance", 'legalName': "Josh's Finance LLC", 'url': SITE + '/',
       'logo': SITE + '/apple-touch-icon.png', 'email': EMAIL, 'founder': {'@id': SITE + '/#josh'},
       'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL, 'url': SITE + '/contact/'},
       'sameAs': [s[1] for s in SOCIAL] + ['https://beforethetrade.com/']}
JOSH = {'@type': 'Person', '@id': SITE + '/#josh', 'name': 'Josh', 'alternateName': "Josh's Finance", 'url': SITE + '/about/', 'image': SITE + '/josh.webp',
        'jobTitle': "Creator of Josh's Finance", 'worksFor': {'@id': SITE + '/#org'},
        'knowsAbout': ['Technical analysis', 'Cryptocurrency', 'Bitcoin', 'XRP', 'Stocks', 'AI for market research'], 'sameAs': [s[1] for s in SOCIAL]}
WEB = {'@type': 'WebSite', '@id': SITE + '/#site', 'name': "Josh's Finance", 'url': SITE + '/', 'publisher': {'@id': SITE + '/#org'}, 'inLanguage': 'en-US'}

def page(path, title, desc, body, kind='WebPage', extra=(), og='og.jpg', robots='index, follow, max-image-preview:large'):
    url = SITE + path
    graph = [ORG, JOSH, WEB, dict({'@type': kind, '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'isPartOf': {'@id': SITE + '/#site'}, 'inLanguage': 'en-US'},
             **({'mainEntity': {'@id': SITE + '/#josh'}} if kind == 'ProfilePage' else {'about': {'@id': SITE + '/#org'}})), *extra]
    if path != '/':
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': title.split(' | ')[0], 'item': url}]})
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')
    nav = ''.join(f'<a href="{u}"{" aria-current=page" if u == path else ""}>{n}</a>' for u, n in NAV)
    foot = ''.join(f'<li><a href="{u}" {OUT}>{n}</a></li>' for n, u, _, _ in SOCIAL)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0a0e1c">
<meta property="og:site_name" content="Josh's Finance">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@joshs_finance">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/montserrat.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v=8">
<script type="application/ld+json">{ld}</script>
<script src="/track.js" defer></script>
<script src="/motion.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="w"><a class="brand" href="/"><img src="/favicon.svg" alt="" width="36" height="36">Josh's Finance</a>
<nav class="wide" aria-label="Main">{nav}</nav><a class="btn sm" href="/free/">Start free</a>
<details class="menu"><summary>Menu</summary><nav aria-label="Mobile">{nav}</nav></details></div></header>
<main id="main">
{body}
</main>
<footer class="site"><div class="w"><div class="fcols">
<div><h2>Josh's Finance</h2><p>Crypto, stocks and AI, explained by Josh.</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h2>Follow</h2><ul>{foot}</ul></div>
<div><h2>Learn</h2><ul><li><a href="/courses/">All courses</a></li><li><a href="/free/">Free 7-day course</a></li><li><a href="/newsletter/">Free Sunday newsletter</a></li><li><a href="/xrp-news/">XRP news today</a></li><li><a href="/videos/">Video guides</a></li><li><a href="/xrp-calculator/">XRP calculator</a></li><li><a href="/partners/">Free private Discord</a></li><li><a href="{SKOOL}" {OUT}>Free trading Skool</a></li><li><a href="{AISKOOL}" {OUT}>Free AI Skool</a></li><li><a href="https://beforethetrade.com/">BeforeTheTrade</a></li><li><a href="https://beforetheai.com/">BeforeTheAI</a></li></ul></div>
<div><h2>Site</h2><ul><li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy policy</a></li><li><a href="/terms/">Terms of service</a></li><li><a href="/disclaimer/">Risk and affiliate disclosure</a></li></ul></div></div>
<p class="legal">For education and entertainment only. Not financial advice. Trading involves risk, including the loss of money. Charts and market data by <a href="https://www.tradingview.com/" {OUT}>TradingView</a>. Prices may be delayed. © 2026 Josh's Finance LLC</p></div></footer>
<script src="/app.js?v=6" defer></script>{'<script src="/contact.js" defer></script>' if path == '/contact/' else ''}
</body>
</html>
'''
    out = ROOT + path + 'index.html'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(doc)

TVCREDIT = '<div class="tradingview-widget-copyright"><a href="https://www.tradingview.com/" rel="noopener nofollow" target="_blank"><span class="blue-text">Track all markets on TradingView</span></a></div>'
def tv(widget, height, **cfg):
    base = {'colorTheme': 'dark', 'isTransparent': True, 'locale': 'en', 'width': '100%'}
    if widget != 'ticker-tape': base['height'] = height
    # TradingView's terms: keep its credit under every widget, and never put a referral link in one.
    return (f'<div class="tv tradingview-widget-container"><div class="tradingview-widget-container__widget" style="height:{height}px"></div>{TVCREDIT}'
            f'<script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-{widget}.js" async>{json.dumps({**base, **cfg})}</script></div>')

COINS = [('BITSTAMP:BTCUSD', 'Bitcoin'), ('BITSTAMP:XRPUSD', 'XRP'), ('BITSTAMP:ETHUSD', 'Ethereum'), ('COINBASE:SOLUSD', 'Solana'),
         ('COINBASE:DOGEUSD', 'Dogecoin'), ('COINBASE:ADAUSD', 'Cardano'), ('COINBASE:LINKUSD', 'Chainlink'), ('COINBASE:XLMUSD', 'Stellar'), ('COINBASE:LTCUSD', 'Litecoin')]
STOCKS = [('NASDAQ:NVDA', 'Nvidia'), ('NASDAQ:TSLA', 'Tesla'), ('NASDAQ:SPCX', 'SpaceX'), ('NASDAQ:PLTR', 'Palantir'),
          ('NASDAQ:AAPL', 'Apple'), ('NASDAQ:MSFT', 'Microsoft'), ('NASDAQ:AMZN', 'Amazon'), ('NASDAQ:GOOGL', 'Alphabet'), ('NASDAQ:META', 'Meta')]
def quotes(name, syms):
    return tv('market-quotes', 356, showSymbolLogo=True, symbolsGroups=[{'name': name, 'symbols': [{'name': s, 'displayName': n} for s, n in syms]}])
PRICES = (f'<div class="two"><div><h3>Crypto</h3><div class="box">{quotes("Crypto", COINS)}</div></div><div><h3>Stocks</h3><div class="box">{quotes("Stocks", STOCKS)}</div></div></div>')
TAPE = '<div class="tape">' + tv('ticker-tape', 46, displayMode='adaptive', showSymbolLogo=True, symbols=[{'proName': s, 'title': n} for s, n in
        COINS[:4] + [('FOREXCOM:SPXUSD', 'S&P 500')] + STOCKS[:4]]) + '</div>'

LABEL = {'crypto': 'Crypto', 'stocks': 'Stocks', 'ai': 'AI'}
def stamp(iso): return datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ')
def story(i):
    also = ''
    if i.get('also'): also = f'<span>Also covered by {e(" and ".join([", ".join(i["also"][:-1]), i["also"][-1]] if len(i["also"]) > 1 else i["also"]))}</span>'
    return (f'<li data-cat="{i["cat"]}"><a href="{e(i["url"])}" {OUT}>{e(i["title"])}</a><p><span class="tag {i["cat"]}">{LABEL[i["cat"]]}</span><span>{e(i["source"])}</span>'
            f'<time datetime="{i["date"]}">{stamp(i["date"]).strftime("%b %-d")}</time>{also}</p></li>')
def stories(items): return f'<ol class="news">{"".join(map(story, items))}</ol>' if items else '<p class="empty">New headlines load every hour. Check back soon.</p>'
def pick(cats, per): 
    out = [i for c in cats for i in [x for x in NEWS['items'] if x['cat'] == c][:per]]
    return sorted(out, key=lambda i: -i['score'])
UPDATED = f'Last new headline added <time datetime="{NEWS["updated"]}">{stamp(NEWS["updated"]).strftime("%b %-d, %Y")}</time>.' if NEWS['updated'] else ''

def form(n):
    return f'''<div class="signup" id="signup{n}"><form data-signup novalidate><h3>Get Day 1 in your inbox</h3><p>One 10-minute lesson a day for 7 days. No card needed.</p>
<label for="n{n}">First name</label><input id="n{n}" name="name" autocomplete="given-name" required>
<label for="m{n}">Email</label><input id="m{n}" name="email" type="email" autocomplete="email" required>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn dark" type="submit">Send me the free course</button><p class="err" role="alert"></p>
<p class="fine">Emails come from BeforeTheTrade, my trading community. Unsubscribe anytime. See the <a href="/privacy/">privacy policy</a>. For education only, not financial advice.</p></form>
<div class="done" role="status" hidden><h3>You're in.</h3><p>Day 1 is on its way. Check Promotions if you don't see it. Next, join the free Skool, where the lessons, indicators and chart reviews live.</p><a class="btn dark" href="{SKOOL}" {OUT}>Join the free Skool</a></div>
<noscript><p><a href="https://free.beforethetrade.com/">Sign up on the course page</a></p></noscript></div>'''
SKOOL_LIST = '''<ul class="ticks"><li>Trader Playbook, Modules 0 and 1</li><li>7-Day Chart Reading Challenge</li><li>28 market case studies on video</li><li>6 free TradingView indicators</li><li>Starter kit with AI prompts and 5 cheat sheets</li></ul>'''
DAYS = [('Read a chart in 5 minutes', 'Three questions to answer on any chart before you think about buying.'), ('Risk sizing', 'How to work out a position size so one trade never sinks you.'),
        ('Catalysts', "Earnings, CPI, jobs and Fed days, and how to plan around them."), ('AI market homework', 'A prompt that turns an earnings report into a one-minute brief.'),
        ('Your first trade plan', 'Entry, stop, target and size, written down before you click buy.'), ("What's next", 'Where to keep learning for free.')]
PLAN = ('<div class="get"><h3>What you get each day</h3><ol class="days"><li class="now"><h4>Welcome email</h4><p>Your invite to the free Skool, so you can follow along.</p></li>'
        + ''.join(f'<li><h4>{e(a)}</h4><p>{e(b)}</p></li>' for a, b in DAYS)
        + '<li class="go"><p>Seven emails, about 10 minutes a day.</p><a class="btn dark" href="#signup1">Get Day 1 free</a></li></ol></div>')
OFFER = f'''<section class="offer" id="free"><div class="w"><div><h2>Learn to read a chart in 7 days, free</h2><p>Trend, support and resistance, risk sizing, catalysts and how to use AI for the homework. By the end you'll have written a trade plan.</p>
<h3>You also get the free Skool</h3>{SKOOL_LIST}<p><a class="btn line" href="{SKOOL}" {OUT}>Join the free Skool</a></p></div>{form(1)}{PLAN}</div></section>'''
FOLLOW = '<ul class="social">' + ''.join(f'<li><a href="{u}" {OUT}><b>{n}</b><span>{h}</span><small>{d}</small></a></li>' for n, u, h, d in SOCIAL) + '</ul>'
def head(h1, lead): return f'<div class="w top"><h1>{h1}</h1><p>{lead}</p></div>'

# ---------- course cards ----------
TRADE_COURSES = [('btt-start', 'Trader Playbook: Start Here', 'Eight short lessons on stocks vs crypto, reading candles, sizing a position and writing your first trade plan. One small task in each.'), ('btt-challenge', '7-Day Chart Reading Challenge', 'One 10-minute chart task a day. By day 7 you can read trend, mark support and resistance, and write a full paper-trade plan.'), ('btt-cases', 'Market Case Studies', '28 real market calls from YouTube, grouped by the skill each one teaches. Watch one, take the method, try it on your own chart.')]
AI_COURSES = [('ai-challenge', '7-Day AI Build Challenge', 'Build an assistant that knows your job in 20 to 30 minutes a day. Finish with a 60-second demo and a certificate for LinkedIn.'), ('ai-workshop', 'Claude Workshop', 'Six hands-on builds: a Project that knows your job, your first Skill, a one-page website, a research brief and more.'), ('ai-projects', '20 Proof Projects', 'Real AI builds you can finish in an evening and show your boss, a client or LinkedIn. Every one has a copy-paste prompt.')]
def cards(items, url, pre):
    return '<div class="cgrid">' + ''.join(f'<article class="course"><img src="/img/{i}.webp" alt="{e(t)} course cover" width="620" height="340" loading="lazy"><div><h3>{e(t)}</h3><p>{e(d)}</p><a class="btn" id="{pre}-{i}" href="{url}" {OUT}>Start free</a></div></article>' for i, t, d in items) + '</div>'
def also(items): return '<ul class="also">' + ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in items) + '</ul>'
HOME_COURSES = cards([TRADE_COURSES[0], TRADE_COURSES[1]], SKOOL, 'home').replace('</div></article></div>', '</div></article>' + cards([AI_COURSES[0]], AISKOOL, 'home')[len('<div class="cgrid">'):])

NEWSLETTER = '''<link rel="stylesheet" href="/newsletter/newsletter.css?v=1"><section class="nl-home" id="newsletter" style="--nl-ink:#111729;--nl-a:#ff9447;--nl-on:#1a0d02;--nl-f:Montserrat,system-ui,sans-serif"><div class="nl-w"><img src="/newsletter/cover.webp" width="680" height="880" alt="Cover of The 15-Minute Market Prep" loading="lazy"><div><h2>Know the levels <span>before Monday does.</span></h2><p>Get The 15-Minute Market Prep PDF now, then a free letter every Sunday with the Bitcoin, XRP and stock levels that matter and the week’s calendar.</p><a class="nl-btn" id="home-newsletter" href="/newsletter/">Get the free PDF and letter</a><small>Free. Two short emails a week. Unsubscribe with one click.</small></div></div></section>'''

# ---------- home ----------
page('/', "Josh's Finance | Crypto & Stock Analysis, News and Live Prices",
 "I'm Josh. I break down Bitcoin, XRP and stocks in plain English. Get live prices, today's hottest market news, AI prompts and a free 7-day trading course.",
f'''{TAPE}
<section class="hero"><div class="w"><div class="say"><h1>I'm Josh. I make crypto and stocks make sense.</h1>
<p>I read the charts, follow the news and explain what matters in plain English, so you can make your own call.</p>
<div class="acts"><a class="btn dark" href="/free/">Get my free 7-day course</a><a class="btn ghost" href="/about/">More about me</a></div>
<p class="proof"><b>{SUBS}</b> people subscribe to Josh's Finance <a href="https://www.youtube.com/@JoshsFinance" {OUT}>on YouTube</a></p></div>
<img src="/josh.webp" width="880" height="878" alt="Josh, creator of Josh's Finance, smiling with his arms crossed" fetchpriority="high"></div></section>
<section><div class="w"><div class="hd"><h2>Hottest market news right now</h2><a href="/news/">See all news</a></div>{stories(pick(['crypto', 'stocks'], 3))}<p class="note">Ranked by how new a story is and how many outlets are covering it. {UPDATED}</p></div></section>
{NEWSLETTER}
{OFFER}
<section class="alt"><div class="w"><div class="hd"><h2>Current crypto and stock prices</h2><a href="/markets/">Open charts and the full dashboard</a></div>{PRICES}<p class="note">Holding XRP? <a href="/xrp-calculator/">See what it could be worth with the XRP calculator</a>, or read <a href="/xrp-news/">XRP news today</a>.</p></div></section>
<section id="courses"><div class="w"><div class="hd"><h2>Free courses you can start today</h2><a href="/courses/">See all courses</a></div>{HOME_COURSES}</div></section>
<section class="alt"><div class="w vid"><div><h2>Watch my latest breakdown</h2><p>I cover Bitcoin, XRP and the stocks people are talking about: key levels, catalysts and what would prove me wrong. This player always starts with my newest upload.</p><a class="btn" href="https://www.youtube.com/@JoshsFinance?sub_confirmation=1" {OUT}>Subscribe on YouTube</a></div>
<iframe class="yt" loading="lazy" src="https://www.youtube-nocookie.com/embed/videoseries?list=UUHMV_QJnEK4bUZO_Y-YRaWQ" title="Latest videos from Josh's Finance" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></section>
<section><div class="w split"><div><h2>Let AI do the homework, not the thinking</h2><p>AI is good at reading a long earnings report or arguing the other side of your trade. It's bad at knowing today's price and it can't predict the next one. I'll show you where it helps.</p><a class="btn" href="/ai/">See the AI prompts</a></div><div><h3>AI headlines</h3>{stories(pick(['ai'], 4))}</div></div></section>
<section class="offer"><div class="w"><div><h2>Get my private Discord free for life</h2><p>Sign up for BTCC or Bitunix through my affiliate link, fill out a short form and join the server. No monthly fee.</p></div><p style="margin:0"><a class="btn dark" href="/partners/">See how to get it</a></p></div></section>
<section class="alt" id="follow"><div class="w"><h2>Follow me</h2>{FOLLOW}</div></section>''')

# ---------- about ----------
page('/about/', "About Josh | Josh's Finance",
 "Meet Josh, the creator behind Josh's Finance: a Master's in Business Analytics, over a decade in the markets, and plain-English crypto and stock analysis.",
f'''<div class="w about"><div><h1>Hi, I'm Josh</h1>
<p class="lead">I run Josh's Finance, a YouTube channel about crypto and stocks with {SUBS} subscribers.</p>
<p>I have a Master's degree in Business Analytics and more than a decade of experience across crypto, stocks and traditional markets. I like data, I like charts, and I don't like hype.</p>
<p>On the channel I look at what price is doing, mark the levels that matter and go through the news behind the move. Bitcoin and XRP are where I spend most of my time, along with the stocks everyone is watching, like Nvidia, Tesla, Palantir and SpaceX.</p>
<p><a class="btn" href="https://www.youtube.com/@JoshsFinance" {OUT}>Watch the channel</a></p></div>
<img src="/josh.webp" width="880" height="878" alt="Josh, creator of Josh's Finance" fetchpriority="high"></div>
<section class="alt"><div class="w"><h2>How I look at a market</h2><dl class="rows"><div><dt>Levels first</dt><dd>I start with support, resistance and trend. If a chart doesn't have a clear level, I say so.</dd></div><div><dt>Then the reason</dt><dd>Earnings, Fed decisions, ETF flows and token unlocks move price. I want to know what's behind a candle and what's coming next.</dd></div><div><dt>Both sides</dt><dd>Every setup has a bull case and a bear case. I cover the price that would prove the idea wrong.</dd></div><div><dt>Your decision</dt><dd>I share analysis for education. I don't know your finances, so I won't tell you what to buy.</dd></div></dl></div></section>
<section><div class="w"><h2>What I'm building</h2><div class="brands">
<article><h3><a href="{SITE}/">Josh's Finance</a></h3><p>The YouTube channel and this site. Crypto and stock analysis, news and live prices.</p></article>
<article><h3><a href="https://beforethetrade.com/">BeforeTheTrade</a></h3><p>My trading community. Free lessons and indicators to start, with a Premium Skool for the full course and private Discord.</p></article>
<article><h3><a href="https://beforetheai.com/">BeforeTheAI</a></h3><p>My AI channel and community. It shows you how to put tools like Claude and ChatGPT to work, step by step.</p></article></div></div></section>
<section class="alt"><div class="w"><h2>Find me here</h2>{FOLLOW}<p class="note">Want to work together? <a href="/contact/">Contact me</a>.</p></div></section>''', kind='ProfilePage')

# ---------- news ----------
cats = ''.join(f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{n}</button>' for k, n in [('all', 'Hottest'), ('crypto', 'Crypto'), ('stocks', 'Stocks'), ('ai', 'AI')])
page('/news/', "Crypto & Stock Market News Today: Hottest Headlines | Josh's Finance",
 "Today's hottest crypto, stock market and AI headlines in one list, ranked by how new they are and how many outlets are covering them. Refreshed every hour.",
 head('Crypto and stock market news today', 'The hottest headlines from major crypto, stock and AI outlets, ranked and filtered so you can skip the noise. Refreshed every hour.') +
f'''<div class="w"><div class="syms" role="group" aria-label="Filter news">{cats}</div>{stories(NEWS['items'])}
<p class="note">{UPDATED} Headlines link to the original publishers, who own their stories. Sponsored posts, press releases and price-prediction articles are filtered out automatically. A headline here is not an endorsement or a trade idea.</p></div>
<section class="alt slim"><div class="w split"><div><h2>Trade the plan, not the headline</h2><p>Day 3 of my free course covers how to plan around earnings, CPI and Fed days.</p></div><p><a class="btn" href="/free/">Get the free course</a></p></div></section>
<section><div class="w"><h2>Coming up on the US calendar</h2><p class="sub">Fed decisions, inflation and jobs reports that often move Bitcoin and stocks.</p><div class="box">{tv('events', 520, importanceFilter='0,1', countryFilter='us')}</div></div></section>''', kind='CollectionPage')

# ---------- markets ----------
btn = ''.join(f'<button type="button" data-s="{s}" aria-pressed="{"true" if k == 0 else "false"}">{n}</button>' for k, (s, n) in enumerate(COINS[:4] + STOCKS[:4]))
page('/markets/', "Live Crypto & Stock Prices: Bitcoin, XRP, Nvidia | Josh's Finance",
 "Free live dashboard with Bitcoin, XRP and stock prices, interactive charts, a crypto heatmap, the Fear & Greed Index and top coins by market cap.",
 TAPE + head('Live crypto and stock prices', 'Prices, charts and market mood on one free page. Pick a market below, or search any coin or stock inside the chart. Holding XRP? Try the <a href="/xrp-calculator/">XRP calculator</a>.') +
f'''<div class="w dash"><section id="charts"><h2>Live chart</h2><div class="syms" role="group" aria-label="Choose a market">{btn}</div><div class="box" id="chart"></div></section>
<section id="prices"><h2>Major crypto and stocks</h2>{PRICES}</section>
<section class="join"><div><h2>Want to learn to read these charts?</h2><p>My free Skool has lessons on stocks, crypto and technical analysis, plus 6 TradingView indicators.</p></div><a class="btn dark" href="{SKOOL}" {OUT}>Join the free Skool</a></section>
<div class="two"><section id="sentiment"><h2>Fear &amp; Greed Index</h2><p class="sub">How nervous or greedy crypto traders are, from 0 (extreme fear) to 100 (extreme greed).</p><div class="box fg"><strong id="fv">--</strong><em id="fl">Loading</em><dl><div><dt>Yesterday</dt><dd id="fy">--</dd></div><div><dt>A week ago</dt><dd id="fw">--</dd></div></dl><p>Source: <a href="https://alternative.me/crypto/fear-and-greed-index/" {OUT}>alternative.me</a>. Updated daily.</p></div></section>
<section id="heatmap"><h2>Crypto heatmap</h2><p class="sub">Bigger squares are bigger coins. Green is up over the last 24 hours, red is down.</p><div class="box">{tv('crypto-coins-heatmap', 420, dataSource='Crypto', blockSize='market_cap_calc', blockColor='24h_close_change|5', hasTopBar=False, isZoomEnabled=True)}</div></section></div>
<section id="coins"><h2>All crypto prices today</h2><p class="sub">Price, today's change (since midnight UTC), market cap and volume for the largest coins.</p><div class="box">{tv('screener', 520, defaultColumn='overview', screener_type='crypto_mkt', displayCurrency='USD')}</div></section>
<p class="note">I use TradingView for the charts in my videos. <a href="https://www.tradingview.com/?aff_id=113586" target="_blank" rel="noopener sponsored">Get TradingView</a> (affiliate link, I may earn a commission).</p>
<noscript><p>Turn on JavaScript to see the live charts and prices.</p></noscript></div>''', og='og-markets.jpg')

# ---------- XRP calculator ----------
SUPPLY, SUPPLY_TXT = 63.75, 'December 26, 2026'      # XRP in circulation, in billions. Update every month or so.
def usd(n): return f'${n:,.0f}'
def cap(n): return f'${n/1000:,.2f} trillion' if n >= 1000 else f'${n:,.1f} billion'
HOLD, GOALS = [1000, 5000, 10000, 50000], [1, 2, 5, 10, 25]
worth = ''.join(f'<tr><th scope="row">${g}</th>' + ''.join(f'<td>{usd(h*g)}</td>' for h in HOLD) + f'<td>{cap(SUPPLY*g)}</td></tr>' for g in GOALS)
need = ''.join(f'<tr><th scope="row">${g}</th><td>{1e6/g:,.0f} XRP</td><td>{cap(SUPPLY*g)}</td></tr>' for g in GOALS + [100])
QA = [('How much XRP do I need to be a millionaire?', f'Divide $1,000,000 by the XRP price you have in mind. At $5 you would need 200,000 XRP. At $10 you would need 100,000 XRP. A $10 price would also put the market cap at about {cap(SUPPLY*10)}, based on {SUPPLY} billion XRP in circulation.'),
      ('How much is 5,000 XRP worth?', 'Multiply 5,000 by the price. At $1 it is $5,000, at $2 it is $10,000 and at $5 it is $25,000. The calculator above uses the live price.'),
      ('Why does market cap matter for an XRP target?', f'Market cap is the price times the coins in circulation. With about {SUPPLY} billion XRP circulating, every extra $1 on the price adds about ${SUPPLY} billion. It shows how big XRP would have to get for a target to happen.'),
      ('Does the calculator include fees and taxes?', 'No. Exchange fees, spreads and taxes all lower what you keep.'),
      ('Is this a price prediction?', 'No. You choose the price and the calculator does the math. Nobody can know where XRP will trade.')]
page('/xrp-calculator/', "XRP Calculator: How Much Could Your XRP Be Worth? | Josh's Finance",
 "Free XRP calculator. See what your XRP is worth at any price, the market cap that price needs, your profit, and how much XRP you need to reach $1 million.",
 head('XRP calculator', 'See what your XRP would be worth at any price, how big XRP would have to get, and how much you need to reach a goal.') +
f'''<section class="flush"><div class="w calc" id="xc" data-supply="{SUPPLY}"><form class="fields" novalidate>
<label for="xa">How much XRP do you have?</label><input id="xa" inputmode="decimal" value="5,000" autocomplete="off">
<label for="xt">Target price in USD</label><input id="xt" inputmode="decimal" value="5" autocomplete="off">
<div class="syms" role="group" aria-label="Pick a target price">{''.join(f'<button type="button" data-xt="{g}" aria-pressed="{"true" if g == 5 else "false"}">${g}</button>' for g in GOALS)}</div>
<label for="xb">Your average buy price in USD (optional)</label><input id="xb" inputmode="decimal" autocomplete="off">
<label for="xg">Your goal in USD</label><input id="xg" inputmode="decimal" value="1,000,000" autocomplete="off">
</form><div class="out" aria-live="polite"><p>Worth at your target</p><strong id="xv">$25,000</strong>
<dl><div><dt>Worth today</dt><dd id="xn">Loading price</dd></div><div><dt>Profit at your target</dt><dd id="xp">Add your buy price</dd></div><div><dt>XRP market cap needed</dt><dd id="xm">{cap(SUPPLY*5)}</dd></div><div><dt>Compared with today</dt><dd id="xx">Loading price</dd></div><div><dt>XRP needed for your goal</dt><dd id="xq">200,000 XRP</dd></div></dl>
<p class="fine" id="xs">Loading the live XRP price from Coinbase.</p></div></div>
<div class="w"><p class="note">Market cap uses {SUPPLY} billion XRP in circulation, as reported on {SUPPLY_TXT}. Supply grows over time, which raises the market cap any price needs. This is math, not a prediction or financial advice.</p><noscript><p class="note">Turn on JavaScript to use the calculator. The tables below work without it.</p></noscript></div></section>
<section class="alt"><div class="w"><h2>What XRP would be worth at each price</h2><p class="sub">Find the price on the left, then the amount you hold.</p><div class="scroll" tabindex="0" role="region" aria-label="XRP value table"><table><thead><tr><th scope="col">XRP price</th>{''.join(f'<th scope="col">{h:,} XRP</th>' for h in HOLD)}<th scope="col">Market cap needed</th></tr></thead><tbody>{worth}</tbody></table></div></div></section>
<section><div class="w"><h2>How much XRP to be a millionaire?</h2><p class="sub">It depends on the price, and the higher prices need XRP to be worth far more than it is now.</p><div class="scroll" tabindex="0" role="region" aria-label="XRP needed for one million dollars"><table><thead><tr><th scope="col">XRP price</th><th scope="col">XRP needed for $1 million</th><th scope="col">Market cap needed</th></tr></thead><tbody>{need}</tbody></table></div></div></section>
<section class="alt slim nogap"><div class="w split"><div><h2>Turn a target into a plan</h2><p>My free 7-day course covers position size, stops and targets.</p></div><p><a class="btn" href="/free/">Get the free course</a></p></div></section>
<section><div class="w faq"><h2>XRP calculator questions</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in QA)}<p class="note"><a href="/xrp-news/">XRP news and key levels today</a> · <a href="/videos/is-5000-xrp-enough/">Is 5,000 XRP enough?</a> · <a href="/markets/">Live charts</a></p></div></section>''',
 extra=[{'@type': 'WebApplication', 'name': 'XRP Calculator', 'url': SITE + '/xrp-calculator/', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Any', 'browserRequirements': 'Requires JavaScript', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@id': SITE + '/#org'}}])

# ---------- partner offer ----------
page('/partners/', "Free Private Trading Discord for Life | Josh's Finance",
 "Sign up for BTCC or Bitunix through Josh's link, fill out a short form, and get the private BeforeTheTrade Discord free for life. See the steps.",
 head('Get my private Discord free for life', 'Three steps: sign up for an exchange through my link, fill out the claim form and join the server. The Discord normally comes with a $69 a month plan.') +
'''<section class="flush"><div class="w"><h2>Step 1: Sign up through my link</h2><p class="sub">Pick one. It has to be a new account, or it won't show under my link. These are affiliate links, so I may earn a commission.</p><div class="two plans even">
<div><h3>BTCC</h3><p class="grow">10% extra on a first deposit of 500 USDT or more, and up to $30,000 in sign-up bonuses.</p><a class="btn" href="https://www.btcc.com/en-US/market-events/kol/new-standard?name=2EKOZM" target="_blank" rel="noopener sponsored">Sign up for BTCC</a></div>
<div><h3>Bitunix</h3><p class="grow">Up to $30,000 in potential rewards for new users.</p><a class="btn" href="https://www.bitunix.com/register?vipCode=JoshsFinance" target="_blank" rel="noopener sponsored">Sign up for Bitunix</a></div></div>
<p class="note">Each exchange decides who can open an account. Check the <a href="https://www.btcc.com/en-US/detail/142641" target="_blank" rel="noopener">BTCC user agreement</a> or <a href="https://www.bitunix.com/hub/academy/course/use-bitunix-in-the-united-states?id=122" target="_blank" rel="noopener">Bitunix availability guide</a> before you sign up. Bonuses come from the exchange and have conditions. Crypto futures and leverage can lose money fast, including everything you deposit.</p></div></section>
<section class="alt"><div class="w split"><div><h2>Step 2: Fill out the claim form</h2><p>I need your exchange UID, Discord username and email. Without the form I can't tell which sign-up is yours.</p><a class="btn" href="https://docs.google.com/forms/d/e/1FAIpQLSfQTxIlt8ZBgz96RWW1o_dm4ViVt_KDBcpdmutK1mZctJvHJw/viewform" target="_blank" rel="noopener">Fill out the claim form</a></div><div><h2>Step 3: Join the Discord</h2><p>Join now with the same username you put in the form. Once I match your UID to my partner dashboard, I unlock the private channels for you. You pay nothing, and you get:</p><ul class="ticks" style="margin-top:14px"><li>Crypto and stock trade alerts</li><li>Daily market analysis</li><li>A private chat with other members</li></ul><a class="btn" style="margin-top:0" href="https://discord.gg/beforethetrade" target="_blank" rel="noopener">Join the Discord</a></div></div></section>
<section><div class="w faq"><h2>Questions</h2><details><summary>Is the Discord really free for life?</summary><p>Yes. Once your sign-up shows under my link, you keep access with no monthly fee for as long as the private Discord is running.</p></details><details><summary>Do I have to do every step?</summary><p>Yes. Signing up earns the access, the form is how I find your account, and joining the server is how I unlock the private channels for you.</p></details><details><summary>Do I have to deposit or trade?</summary><p>Not for the Discord. The exchange bonuses have their own deposit and trading rules, and you should never trade just to earn one.</p></details><details><summary>Where do I find my UID?</summary><p>Log in to the exchange and open your profile or account page. The UID is the number listed there.</p></details><details><summary>What will you ask me for?</summary><p>Your exchange, UID, Discord username, email and sign-up date. I will never ask for a password, seed phrase, API key or your balance.</p></details><details><summary>How do you make money from this?</summary><p>The exchange may pay me a commission when you join or trade. That is how I can give you the Discord free.</p></details><p class="note">Read the <a href="/disclaimer/#affiliate">affiliate disclosure</a> and <a href="/privacy/">privacy policy</a>.</p></div></section>''')

# ---------- AI ----------
PROMPTS = [
 ('Get the day in five lines', 'Use this before you open a chart. It needs an AI tool with web search turned on.',
  "Search today's news for [Bitcoin / XRP / ticker]. Give me the 5 developments most likely to matter to price. For each one: what happened, the date, the source link, and whether it is confirmed or a rumor. Leave out price predictions. If you can't find a source, leave it out."),
 ('Argue against my idea', 'Good for catching the thing you were hoping not to see.',
  "I'm thinking about buying [asset] because [my reason]. Make the strongest case against it. List the 3 facts that would prove me wrong, how I could check each one, and what I might be ignoring because I want this to work. Don't tell me whether to buy."),
 ('Read the earnings report for me', 'Paste the report or attach the file so it works from the real document.',
  "Read the attached earnings report. In plain English: revenue and earnings compared with last year, any change in guidance, the biggest risk management mentions, and one number I should look up next. Quote the line each figure comes from. If something isn't in the document, say so."),
 ('Review my trade after it closes', "The one most people skip. It works best when you're honest about the plan.",
  "Here is my trade. Entry: [price]. Stop: [price]. Target: [price]. Exit: [price]. Position size: [size]. Plan before entry: [plan]. Compare what I did with what I planned. Tell me one thing I did well, one rule I broke and one change for next time. Judge the process, not the profit."),
]
prompts = ''.join(f'<article class="prompt"><h3>{e(t)}</h3><p>{e(d)}</p><pre id="p{k}" tabindex="0">{e(p)}</pre><button type="button" class="btn sm" data-copy="p{k}">Copy prompt</button></article>' for k, (t, d, p) in enumerate(PROMPTS))
page('/ai/', "AI for Crypto & Stock Research: Free Prompts and News | Josh's Finance",
 "How to use Claude, ChatGPT and Gemini for crypto and stock research: 4 free copy-paste prompts, what AI gets wrong, and the latest AI headlines.",
 head('AI for crypto and stock research', "AI won't tell you where Bitcoin goes next. It can save you hours of reading and catch holes in your plan. Here's how to use it well.") +
f'''<section class="flush"><div class="w"><h2>Four prompts to copy</h2><p class="sub">They work in Claude, ChatGPT or Gemini. Swap the parts in [brackets] for your own details.</p><div class="prompts">{prompts}</div></div></section>
<section class="alt"><div class="w"><h2>Where AI helps, and where it doesn't</h2><div class="two text"><div><h3>Use it for</h3><ul><li>Summarizing filings, earnings calls and long articles</li><li>Explaining a term or an indicator in plain English</li><li>Listing the bull case and the bear case</li><li>Turning a messy idea into a written plan</li><li>Reviewing your trade journal for repeat mistakes</li></ul></div><div><h3>Don't trust it for</h3><ul><li>Live prices, unless it shows you a current source</li><li>Price predictions, however confident they sound</li><li>Exact numbers you haven't checked against the original</li><li>Deciding how much of your money to risk</li><li>Anything that needs your passwords, keys or seed phrase</li></ul></div></div></div></section>
<section><div class="w split"><div><h2>AI news</h2><p class="sub">What's happening with the companies and tools moving this market.</p></div><div>{stories(pick(['ai'], 8))}<p class="note"><a href="/news/">See crypto and stock news too</a></p></div></div></section>
<section class="offer"><div class="w"><div><h2>Build your own AI assistant in 7 days</h2><p>BeforeTheAI is my other channel. The free challenge takes 20 to 30 minutes a day, there's no coding, and you finish with an assistant that knows your job.</p><div class="acts"><a class="btn dark" href="{AICOURSE}" {OUT}>Start the free AI challenge</a><a class="btn ghost" href="{AISKOOL}" {OUT}>Join the free AI Skool</a></div></div>
<div><h3>Free AI guides</h3><ul class="links"><li><a href="https://beforetheai.com/guides/claude-projects">Set up a Claude Project</a></li><li><a href="https://beforetheai.com/guides/claude-skills">Claude Skills explained</a></li><li><a href="https://beforetheai.com/guides/claude-inbox-assistant">Use Claude as your inbox assistant</a></li><li><a href="https://beforethetrade.com/learn/ai-stock-analysis/">Use AI to analyze a stock</a></li><li><a href="https://www.youtube.com/@BeforeTheAI" {OUT}>Watch BeforeTheAI on YouTube</a></li></ul></div></div></section>''')

# ---------- free ----------
page('/free/', "Free 7-Day Trading Course for Beginners | Josh's Finance",
 "Sign up free: a 7-day email course on reading charts, sizing risk and using AI, plus the BeforeTheTrade Skool with lessons and 6 TradingView indicators.",
f'''<section class="offer first"><div class="w"><div><h1>Free 7-day trading course</h1><p>One short lesson a day on stocks and crypto, written for beginners. You'll finish with a real trade plan instead of a hunch.</p>
<h3>You also get the free Skool</h3>{SKOOL_LIST}<p><a class="btn line" href="{SKOOL}" {OUT}>Join the free Skool</a></p></div>{form(2)}</div></section>
<section><div class="w"><h2>What lands in your inbox</h2><p class="sub">You'll get a welcome email with your Skool invite first, then these lessons.</p><ol class="days">{''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in DAYS)}</ol></div></section>
<section class="alt"><div class="w"><h2>Free or Premium?</h2><p class="sub">Start free. Most people should.</p><div class="two plans"><div><h3>Free Skool</h3><strong>$0</strong>{SKOOL_LIST}<a class="btn" href="{SKOOL}" {OUT}>Join free</a></div>
<div><h3>Premium Skool</h3><strong>$69 <small>a month</small></strong><ul class="ticks"><li>The full 42-lesson Trader Playbook</li><li>Private Discord with trade alerts and daily analysis</li><li>4 invite-only TradingView indicators</li><li>65 cheat sheets and 60 AI trading prompts</li><li>Weekly Sunday live with me</li></ul><a class="btn line" href="{PREMIUM}" {OUT}>See Premium</a></div></div><p class="note">Premium is billed by Skool. The checkout page shows the current price and terms. Results are never guaranteed.</p></div></section>
<section><div class="w faq"><h2>Questions</h2><details><summary>Is it really free?</summary><p>Yes. The email course and the free Skool cost nothing and don't ask for a card. Premium is optional.</p></details><details><summary>Do I need any experience?</summary><p>No. Day 1 starts from the beginning, and you don't need to place a trade to follow along.</p></details><details><summary>Will you tell me what to buy?</summary><p>No. You'll learn how to read a chart and build a plan. What you do with your money is your decision.</p></details><details><summary>How do I stop the emails?</summary><p>Use the unsubscribe link in any email, or <a href="/contact/">contact me</a>.</p></details></div></section>''')

# ---------- courses ----------
COURSE_LD = {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'item': {'@type': 'Course', 'name': t, 'description': d, 'url': SITE + '/courses/', 'provider': {'@id': SITE + '/#org'}}} for n, (i, t, d) in enumerate(TRADE_COURSES + AI_COURSES)]}
page('/courses/', "Free Trading and AI Courses by Josh | Josh's Finance",
 "Free courses from Josh on reading charts, managing risk and using AI, plus the full 42-lesson Trader Playbook and AI Operator course when you want more.",
f'''<div class="w top"><div class="chead"><div><h1>My courses, all in one place</h1><p>I teach two things: how to read a market, and how to put AI to work. Both start free, and both make you do something instead of just watching me talk.</p>
<div class="acts"><a class="btn" href="#trading">Learn to trade</a><a class="btn line" href="#ai">Learn AI</a></div></div><figure class="lesson" aria-hidden="true"><svg viewBox="0 0 440 215"><g class="u" style="--i:0"><path d="M14 143V176"/><rect x="8" y="150" width="12" height="20" rx="1.5"/></g><g class="d" style="--i:1"><path d="M33 138V171"/><rect x="27" y="150" width="12" height="8" rx="1.5"/></g><g class="u" style="--i:2"><path d="M52 129V169"/><rect x="46" y="138" width="12" height="20" rx="1.5"/></g><g class="d" style="--i:3"><path d="M71 124V155"/><rect x="65" y="138" width="12" height="8" rx="1.5"/></g><g class="u" style="--i:4"><path d="M90 109V153"/><rect x="84" y="120" width="12" height="26" rx="1.5"/></g><g class="u" style="--i:5"><path d="M109 96V134"/><rect x="103" y="104" width="12" height="16" rx="1.5"/></g><g class="d" style="--i:6"><path d="M128 91V126"/><rect x="122" y="104" width="12" height="10" rx="1.5"/></g><g class="u" style="--i:7"><path d="M147 82V124"/><rect x="141" y="92" width="12" height="22" rx="1.5"/></g><g class="u" style="--i:8"><path d="M166 69V100"/><rect x="160" y="76" width="12" height="16" rx="1.5"/></g><g class="d" style="--i:9"><path d="M185 64V92"/><rect x="179" y="76" width="12" height="10" rx="1.5"/></g><g class="d" style="--i:10"><path d="M204 77V113"/><rect x="198" y="86" width="12" height="14" rx="1.5"/></g><g class="d" style="--i:11"><path d="M223 86V123"/><rect x="217" y="100" width="12" height="12" rx="1.5"/></g><g class="u" style="--i:12"><path d="M242 87V121"/><rect x="236" y="98" width="12" height="14" rx="1.5"/></g><g class="u" style="--i:13"><path d="M261 72V105"/><rect x="255" y="80" width="12" height="18" rx="1.5"/></g><g class="u" style="--i:14"><path d="M280 59V94"/><rect x="274" y="72" width="12" height="8" rx="1.5"/></g><g class="d" style="--i:15"><path d="M299 62V100"/><rect x="293" y="72" width="12" height="16" rx="1.5"/></g><g class="d" style="--i:16"><path d="M318 81V116"/><rect x="312" y="88" width="12" height="18" rx="1.5"/></g><g class="d" style="--i:17"><path d="M337 94V124"/><rect x="331" y="106" width="12" height="10" rx="1.5"/></g><g class="u" style="--i:18"><path d="M356 91V122"/><rect x="350" y="100" width="12" height="16" rx="1.5"/></g><g class="u" style="--i:19"><path d="M375 68V113"/><rect x="369" y="82" width="12" height="18" rx="1.5"/></g><g class="d" style="--i:20"><path d="M394 71V105"/><rect x="388" y="82" width="12" height="12" rx="1.5"/></g><g class="u" style="--i:21"><path d="M413 78V103"/><rect x="407" y="86" width="12" height="8" rx="1.5"/></g><path class="ln" pathLength="1" d="M150 62H432"/><path class="ln two" pathLength="1" d="M150 128H432"/><text x="150" y="52">Resistance</text><text class="two" x="150" y="148">Support</text></svg></figure></div>
<dl class="facts"><div><dt>YouTube subscribers</dt><dd>{SUBS}</dd></div><div><dt>real market calls to study, free</dt><dd>28</dd></div><div><dt>AI projects to build, free</dt><dd>20</dd></div><div><dt>to start, no card</dt><dd>$0</dd></div></dl></div>
<section class="alt" id="trading"><div class="w"><h2>Learn to trade stocks and crypto</h2><p class="sub">Free inside my BeforeTheTrade Skool. Want lessons by email instead? <a href="/free/">Get the free 7-day course</a>.</p>{cards(TRADE_COURSES, SKOOL, 'trade')}</div></section>
<section id="premium"><div class="w"><h2>Ready for the full Trader Playbook?</h2><p class="sub">Premium is the whole system, plus people to practice it with.</p><div class="prem"><div><img src="/img/btt-playbook.webp" width="620" height="340" loading="lazy" alt="Trader Playbook full course cover"><strong class="cost">$69 <small>a month, cancel anytime</small></strong><p>Join the free Skool first and you can read one full Premium lesson before you decide.</p><p class="status"><b>What's ready today:</b> all 34 Premium lessons are written and live. I add the lesson videos as I record them.</p><div class="acts"><a class="btn" id="premium-join" href="{PREMIUM}" {OUT}>Join Premium</a><a class="btn line" id="premium-try" href="{SKOOL}" {OUT}>Try a lesson free</a></div></div>{also([('Trader Playbook, full course', 'Technical analysis, stock and crypto fundamentals, trading with AI, risk, psychology and a capstone.'), ('Strategy Playbooks', 'Six rule-based setups with the trigger, the exit and the mistakes to avoid.'), ('TradingView Indicator Pack', 'Four invite-only indicators, with how to set up and use each one.'), ('AI for Trading', 'Eight hands-on lessons on using AI for news, research, screeners and journal reviews.'), ('AI Prompt Vault', '60 prompts and 12 step-by-step workflows for Claude, ChatGPT and Gemini.'), ('Crypto Deep Dive', 'Market cycles, tokenomics, leverage, on-chain data and keeping your coins secure.'), ('Cheat Sheets, Quizzes and Trader Levels', '65 cheat sheets, practice tests and a five-level roadmap that tells you what to learn next.'), ('Private Discord and a weekly live', 'Trade alerts, daily analysis and chart reviews with me on Sundays.')])}</div></div></section>
<section class="alt" id="ai"><div class="w"><h2>Put AI to work</h2><p class="sub">Free inside my BeforeTheAI Skool. I'm an AWS Certified AI Practitioner and AI Business Strategist, and none of this needs coding.</p>{cards(AI_COURSES, AISKOOL, 'ai')}<p class="note">Want more? <a id="ai-premium" href="{AIPREMIUM}" {OUT}>BeforeTheAI Premium</a> is $29 a month for the first 50 members, then $49. <a href="https://beforetheai.com/courses">See what's in it</a>.</p></div></section>
<section><div class="w vid"><div><h2>Not sure about me yet?</h2><p>Fair enough. Watch my newest video and see if you like how I explain things. I cover the bull case, the bear case and the price that would prove me wrong.</p><a class="btn line" href="/about/">More about me</a></div>
<iframe class="yt" loading="lazy" src="https://www.youtube-nocookie.com/embed/videoseries?list=UUHMV_QJnEK4bUZO_Y-YRaWQ" title="Latest videos from Josh's Finance" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></section>
<section class="alt"><div class="w faq"><h2>Before you join</h2>{'<details><summary>Can I see a Premium lesson before I pay?</summary><p>Yes. Join the free Skool and open "Go Premium: What You Unlock". It includes one full Premium lesson, free.</p></details><details><summary>I\'ve never placed a trade. Is this too advanced?</summary><p>No. The free lessons start from zero, and every task can be done on paper without risking money.</p></details><details><summary>Where do the courses live?</summary><p>On Skool, a community and course site that works in your browser or its phone app. You make a free account when you join.</p></details><details><summary>Will this make me money?</summary><p>Nobody can promise that. You\'ll learn how to read a chart, size a position and follow a plan. Trading involves risk and you can lose money.</p></details><details><summary>How do I cancel Premium?</summary><p>Cancel anytime in your Skool settings. Skool handles the billing, and its checkout page shows the current price and terms.</p></details>'}<p class="note">Something else? <a href="/contact/">Contact me</a>. Education only, not financial advice.</p></div></section>''', kind='CollectionPage', extra=[COURSE_LD])

# ---------- contact ----------
def mail(subject, label): return f'<a href="mailto:{EMAIL}?subject={subject.replace(" ", "%20")}">{label}</a>'
page('/contact/', "Contact Josh | Josh's Finance", "Contact Josh's Finance about sponsorships, collaborations, your free course, Skool membership, privacy requests or a website problem.",
 head('Contact me', f'Email <a href="mailto:{EMAIL}">{EMAIL}</a>, or write your message below.') +
f'''<div class="w doc"><form class="compose" data-compose data-user="josh" data-host="joshsfinance.com"><h2>Send a message</h2><p>Write it here, then send it from your own email so I can reply.</p>
<label for="tp">What's it about?</label><select id="tp" name="topic"><option>Sponsorship or collaboration</option><option>Course or Skool help</option><option>Video idea</option><option>Privacy request</option><option>Website problem</option><option>Something else</option></select>
<label for="ms">Your message</label><textarea id="ms" name="message" rows="5"></textarea>
<div class="acts"><button class="btn" type="button" data-send="mail">Open in my email app</button><button class="btn line" type="button" data-send="gmail">Open in Gmail</button><button class="btn line" type="button" data-copy-mail>Copy the address</button></div><p class="say" role="status"></p></form><h2>Sponsorships and collaborations</h2><p>Tell me about your brand, the idea, your timeline and your budget. {mail("Sponsorship or collaboration", "Email about working together")}.</p>
<h2>Free course or Skool help</h2><p>Didn't get Day 1, or can't get into the community? Include the email you signed up with. {mail("Course or Skool help", "Email for help")}.</p>
<h2>Video ideas and questions</h2><p>Want a coin or stock covered? {mail("Video idea", "Send your idea")}, or comment on any <a href="https://www.youtube.com/@JoshsFinance" {OUT}>YouTube video</a>. I can't give personal financial advice.</p>
<h2>Privacy requests and site problems</h2><p>To see, correct or delete your information, {mail("Privacy request", "send a privacy request")}. For a broken page or a wrong headline, {mail("Website problem", "report a problem")}.</p>
<h2>Billing and cancellations</h2><p>Memberships are billed by the platform where you joined, so manage or cancel them there. If you get stuck, email me with the platform and plan name.</p>
<h2>Watch out for impersonators</h2><p>I'll never message you first to offer an investment, ask you to send crypto or ask for a password, seed phrase or card number. If an account does that, it isn't me.</p></div>
<section class="alt"><div class="w"><h2>My real accounts</h2>{FOLLOW}</div></section>''', kind='ContactPage')

# ---------- policies ----------
def policy(path, title, desc, body): page(path, f"{title} | Josh's Finance", desc, f'<div class="w top"><h1>{title}</h1><p>Last updated: {EDITED_TXT}</p></div><div class="w doc">{body}</div>')
policy('/privacy/', 'Privacy Policy', "What information joshsfinance.com collects, how the free course sign-up works, which outside services load on the site, and how to have your data removed.", f'''
<p>This policy covers joshsfinance.com, run by Josh's Finance LLC. Services we link to, such as Skool and YouTube, have their own policies.</p>
<h2>What you give us</h2><p><b>Free course sign-up.</b> When you fill in the form, we collect your first name, your email address and the fact that you signed up on this site. We use it to send the 7-day course, your Skool invite and occasional related emails about our lessons and memberships. Every email has a way to unsubscribe. Our sign-up form uses Cloudflare Turnstile to block bots, which checks technical details of your browser and connection.</p><p><b>Sunday newsletter.</b> If you sign up for the newsletter or its free PDF, we collect your first name, email address and which page you signed up on, and we send you the PDF and up to two emails a week. They cover the topic you signed up for, our recent videos and invites to our free community. If you signed up for our free course or community, you may also get the newsletter. We record whether a letter was opened and which links were clicked, so we can see what's useful. Every letter has an unsubscribe link that works right away.</p><p><b>Free Discord claims.</b> If you claim the free Discord, we collect your exchange, UID, Discord username, email and sign-up date through a Google Form. We use them to confirm the sign-up in our partner dashboard and give you access.</p><p><b>Messages.</b> If you email us, we keep your address and message so we can reply.</p><p>Please don't send passwords, seed phrases, exchange logins or card numbers. We never need them.</p>
<h2>What is collected automatically</h2><p>The site is hosted on GitHub Pages and may be delivered through Cloudflare. They process technical details such as your IP address, browser type and the page requested to deliver and protect the site. We don't use advertising pixels.</p><p><b>Analytics.</b> We use Google Analytics to count visits, see which pages and links people use, and learn which site or video sent them. It sets cookies and receives your device details, approximate location and the pages you view. We don't send it your name, email or messages, and we have advertising features turned off. In the European Economic Area, the UK and Switzerland, analytics cookies are off by default. Analytics does not load if your browser sends a Do Not Track or Global Privacy Control signal. See <a href="https://policies.google.com/technologies/partner-sites" {OUT}>how Google uses this data</a>.</p>
<h2>Outside services on our pages</h2><ul><li><b>Google</b> receives and stores the sign-up form through Google Apps Script, and is used to send our email. See <a href="https://policies.google.com/privacy" {OUT}>Google's privacy policy</a>.</li><li><b>TradingView</b> supplies the charts, prices and calendar. See <a href="https://www.tradingview.com/privacy-policy/" {OUT}>TradingView's privacy policy</a>.</li><li><b>YouTube</b> supplies the video player, in its privacy-enhanced mode. It may use cookies or similar storage when you press play.</li><li><b>Alternative.me</b> supplies the Fear &amp; Greed Index.</li><li><b>Coinbase</b> supplies the XRP price in the XRP calculator. The numbers you type into the calculator stay in your browser.</li></ul><p>Your browser contacts these services directly when a page uses them, so they can see your IP address and browser details. They may use cookies under their own policies.</p>
<h2>How information is shared</h2><p>We don't sell your personal information. We share it only with the service providers that help us run the site and send email, when the law requires it, or to protect our rights or the safety of others.</p>
<h2>Memberships and affiliate links</h2><p>Skool, Whop and similar platforms handle accounts and payments. We can see the membership details they show to creators, but not your card number. Some links carry a referral code that tells a partner you came from us. They don't include your name or email. See the <a href="/disclaimer/#affiliate">affiliate disclosure</a>.</p>
<h2>How long we keep it, and your choices</h2><p>We keep sign-up details while you're subscribed and for as long afterward as we need them to honor your unsubscribe request, keep business records and meet legal duties. You can ask to see, correct or delete your information by emailing <a href="mailto:{EMAIL}?subject=Privacy%20request">{EMAIL}</a>. Depending on where you live, you may have further rights under local law.</p>
<h2>Children</h2><p>This site isn't directed to children under 13, and we don't knowingly collect their information. If you think a child has signed up, email us and we'll delete it.</p>
<h2>Security and changes</h2><p>We take reasonable steps to protect information, but no online service is completely secure. If this policy changes, we'll update the date at the top.</p>''')

policy('/terms/', 'Terms of Service', "The terms for using joshsfinance.com: educational content, market data, news headlines, memberships, acceptable use and limits on responsibility.", f'''
<p>These terms apply when you use joshsfinance.com, run by Josh's Finance LLC ("we", "us"). If you don't agree with them, please don't use the site.</p>
<h2>Education, not advice</h2><p>Everything here, including videos, charts, prompts, emails and headlines, is for general education and entertainment. We aren't your financial advisor, broker, lawyer or accountant, and nothing here is a recommendation to buy or sell anything. Your decisions, and their results, are your own. Read the <a href="/disclaimer/">risk disclosure</a>.</p>
<h2>Prices and market data</h2><p>Prices and charts come from third parties. They can be delayed, wrong or unavailable, and they aren't quotes you can trade on. Check with your broker or exchange before you act.</p>
<h2>News headlines</h2><p>Headlines are gathered and ranked automatically and link to the publishers that own them. We don't write, verify or endorse those stories. If you're a publisher and want a headline or feed removed, <a href="/contact/">contact us</a>.</p>
<h2>AI prompts</h2><p>You're free to use the prompts on this site for yourself. AI tools make mistakes, so check anything important against the original source.</p>
<h2>Free course and memberships</h2><p>By signing up for the free course you agree to receive its emails, and you can unsubscribe at any time. Use an email address that belongs to you. Paid memberships are sold on Skool or Whop, not on this site. The price, renewal, cancellation and refund terms shown at checkout apply, along with any consumer rights you have by law.</p>
<h2>Fair use of the site</h2><p>Don't break the law, attack or overload the site, scrape personal information, spread malware, submit other people's details or pretend to be us.</p>
<h2>Our content</h2><p>Our name, logo, photos, videos and writing belong to Josh's Finance LLC or are used with permission. You can link to and share our pages. Please don't copy or resell our content without asking. Other names and trademarks belong to their owners.</p>
<h2>Links to other sites</h2><p>We link to services we don't control, and some links are <a href="/disclaimer/#affiliate">affiliate links</a>. Their own terms and policies apply.</p>
<h2>Limits on our responsibility</h2><p>The site is provided "as is" and "as available". As far as the law allows, we make no warranties about it, and we aren't liable for trading losses or for indirect or consequential losses that come from using it. Nothing in these terms limits rights or liability that can't legally be limited.</p>
<h2>Changes and contact</h2><p>We may update the site and these terms, and we'll change the date at the top when we do. Questions? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>''')

policy('/disclaimer/', 'Risk and Affiliate Disclosure', "Josh's Finance is for education, not financial advice. Read about trading risk, the limits of analysis and AI, and how affiliate links work on this site.", f'''
<h2>Not financial advice</h2><p>Josh's Finance shares opinions and education. We don't know your goals, income or tolerance for risk, so nothing here is personal advice. For that, speak with a qualified professional.</p>
<h2>You can lose money</h2><p>Crypto and stocks can fall quickly, and some assets go to zero. Options, futures and leverage can lose more than you first put in. Don't trade with money you can't afford to lose.</p>
<h2>Analysis can be wrong</h2><p>No chart pattern, indicator, alert or AI tool predicts the future. A setup in a video may be out of date by the time you watch it. Past performance doesn't guarantee future results, and we don't promise any result.</p>
<h2>We may own what we discuss</h2><p>Josh may hold or trade the coins and stocks covered on the channel or this site, and those positions can change without notice.</p>
<h2 id="affiliate">Affiliate links</h2><p>Some links on this site and in our videos and social posts are affiliate or referral links. We may earn a commission if you sign up, deposit or buy through them. Affiliate links on this site are marked. We give people who join BTCC or Bitunix through our link free access to our private Discord. TradingView is not part of that offer. Offers from partners come with their own terms, limits and eligibility rules.</p>
<h2>Our own products</h2><p>BeforeTheTrade and BeforeTheAI are our brands. We earn money when you buy a paid membership.</p>
<h2>Questions</h2><p>Email <a href="mailto:{EMAIL}?subject=Disclosure%20question">{EMAIL}</a>.</p>''')

# ---------- XRP news ----------
# Prices and headlines refresh on their own (scripts/xrp.py). READ is Josh's own view: edit it when the view changes.
XRPD = json.load(open(f'{ROOT}/data/xrp.json')) if os.path.exists(f'{ROOT}/data/xrp.json') else {'days': [], 'items': []}
READ_DAY = '2026-12-28'
READ = """<p>In my last XRP video I said a daily close back under $0.80 would make the breakout a fake-out. That happened on December 27, when XRP closed at $0.789. On December 28 it kept sliding and traded as low as $0.755 on Coinbase during the day.</p>
<p>So the breakout failed for now. I want a daily close above $0.835, with spot buyers leading, before I call the next one real. On the way down, my levels are $0.771, then $0.735, then the $0.715 floor.</p>
<h3>What's behind the move</h3>
<ul><li><b>ETF money is weak.</b> US spot XRP ETFs took in $4.4 million on December 24, their <a href="https://coinedition.com/xrp-price-prediction-ripple-wins-regulatory-battles-so-why-does-xrp-keep-falling/" target="_blank" rel="noopener">first inflow since December 3</a>. December is still <a href="https://www.fxempire.com/forecasts/article/xrp-price-prediction-confirmed-liquidity-sweep-sets-stage-for-a-drop-to-0-70-1655770" target="_blank" rel="noopener">their worst month on record</a>, with about $31.7 million out.</li>
<li><b>The whole market is red.</b> Bitcoin and Ethereum fell on December 28 too, but <a href="https://fool.com/investing/2026/12/28/why-xrp-is-falling-today" target="_blank" rel="noopener">XRP fell harder than both</a>.</li>
<li><b>January 1 is next.</b> Ripple's escrow releases 1 billion XRP every month. Ripple usually locks most of it back up, so the headline sounds bigger than the new supply.</li></ul>"""
LEVELS = [(.90, 'My upside target if $0.835 breaks'), (.835, 'A daily close above this confirms a breakout'), (.80, 'The level XRP lost on December 27'),
          (.771, 'First stop on the way down'), (.735, 'December 22 low'), (.715, 'December 16 low and my floor')]
def day(d, f='%b %-d'): return datetime.strptime(d, '%Y-%m-%d').strftime(f)
XD = XRPD['days']
if XD:
    last, week, hi, lo = XD[0], XD[7], max(XD, key=lambda x: x['h']), min(XD, key=lambda x: x['l'])
    move = (last['c'] / week['c'] - 1) * 100
    xfacts = f"""<dl class="facts"><div><dt>last daily close, {day(last['d'])}</dt><dd>${last['c']:.3f}</dd></div><div><dt>over 7 days</dt><dd>{move:+.1f}%</dd></div><div><dt>30-day high, {day(hi['d'])}</dt><dd>${hi['h']:.3f}</dd></div><div><dt>30-day low, {day(lo['d'])}</dt><dd>${lo['l']:.3f}</dd></div></dl>"""
    xlevels = ''.join(f'<tr><th scope="row">${p:.3f}</th><td>{"Below" if last["c"] < p else "Above"}</td><td class="why">{e(w)}</td></tr>' for p, w in LEVELS)
    xcloses = ''.join(f'<tr><th scope="row">{day(x["d"])}</th><td>${x["c"]:.3f}</td><td>{(x["c"] / XD[k + 1]["c"] - 1) * 100:+.1f}%</td><td>${x["l"]:.3f}</td><td>${x["h"]:.3f}</td></tr>' for k, x in enumerate(XD[:7]))
    XQA = [('What is the XRP price right now?', f'XRP closed at ${last["c"]:.3f} on {day(last["d"], "%B %-d, %Y")} (UTC, Coinbase). The chart on this page shows the live price.'),
           ('What are the key XRP levels to watch?', 'Above price I watch $0.80, then $0.835, then about $0.90. Below it I watch $0.771, $0.735 and $0.715. I use daily closes, not quick spikes.'),
           ('Does the monthly XRP escrow unlock push the price down?', 'Not by itself. One billion XRP is released on the first of each month, and Ripple has usually locked most of it again. What matters is how much stays out and whether buyers absorb it.'),
           ('How often is this page updated?', 'Headlines are checked every hour and prices update after each daily close. My own read has a date on it, so you can see how fresh it is.')]
    XRP_DAY = max([last['d'], READ_DAY] + [i['date'][:10] for i in XRPD['items']])
    page('/xrp-news/', "XRP News Today: Price, Key Levels and Headlines | Josh's Finance",
     "XRP news today in plain English: the latest close, the levels Josh is watching, ETF flows, the next escrow unlock and fresh XRP and Ripple headlines.",
     f"""<div class="w top"><h1>XRP news today</h1><p>Where XRP closed, the levels I'm watching and the headlines behind the move.</p>{xfacts}</div>
<section class="alt"><div class="w doc"><h2 style="margin-top:0">{"My read on XRP" if (stamp(last["d"] + "T00:00:00Z") - stamp(READ_DAY + "T00:00:00Z")).days < 10 else "My last read on XRP"}</h2><p class="note" style="margin:0 0 14px">By <a href="/about/">Josh</a>, written <time datetime="{READ_DAY}T21:00:00Z">{day(READ_DAY, '%B %-d, %Y')}</time></p>{READ}</div></section>
<section><div class="w"><h2>XRP levels I'm watching</h2><p class="sub">Compared with the last daily close of ${last['c']:.3f}. Levels were set in my December 25 video.</p><div class="scroll" tabindex="0" role="region" aria-label="XRP price levels"><table><thead><tr><th scope="col">Level</th><th scope="col">Last close is</th><th scope="col" class="why">Why it matters</th></tr></thead><tbody>{xlevels}</tbody></table></div></div></section>
<section class="alt"><div class="w"><h2>Live XRP chart</h2><div class="box">{tv('symbol-overview', 420, symbols=[['XRP', 'BITSTAMP:XRPUSD|3M']], chartOnly=False)}</div></div></section>
<section><div class="w"><div class="hd"><h2>Latest XRP and Ripple headlines</h2><a href="/news/">See all market news</a></div>{stories(XRPD['items'])}<p class="note">Headlines link to the original publishers. A headline here is not an endorsement or a trade idea.</p></div></section>
<section class="alt"><div class="w vid"><div><h2>Watch: is the $0.80 breakout real?</h2><p>I go through who was buying, what stopped XRP at $0.83 and what would prove the breakout wrong.</p><a class="btn" href="/videos/">See more videos</a></div>
<iframe class="yt" loading="lazy" src="https://www.youtube-nocookie.com/embed/du2nejtlUfg" title="XRP Price Prediction: Is the $0.80 Breakout Real?" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></section>
<section><div class="w"><h2>XRP daily closes this week</h2><div class="scroll" tabindex="0" role="region" aria-label="XRP daily closes"><table><thead><tr><th scope="col">Day (UTC)</th><th scope="col">Close</th><th scope="col">Change</th><th scope="col">Low</th><th scope="col">High</th></tr></thead><tbody>{xcloses}</tbody></table></div><p class="note">Prices from Coinbase. Holding XRP? Use the <a href="/xrp-calculator/">XRP calculator</a> or read <a href="/videos/is-5000-xrp-enough/">Is 5,000 XRP enough?</a></p></div></section>
<section class="alt"><div class="w faq"><h2>XRP questions</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in XQA)}</div></section>""", kind='CollectionPage')

# ---------- videos: one page per video ----------
# To add one: copy an entry. 'secs' is the length, 'up' the upload time, 'ch' the chapters as (seconds, label).
VIDEOS = [
 {'slug': 'can-xrp-10x-again', 'id': '5NENZamhhSg', 'yt': 'Can XRP 10x Again? 3 Cycles Say Only From the Bottom', 'secs': 609, 'up': '2026-12-14T19:45:29-08:00', 'h1': 'Can XRP 10x again?', 'title': 'Can XRP 10x Again? What 3 Past Cycles Show', 'desc': 'XRP gained 10x or more in all three cycles since 2017, but only from a bear market bottom. See each run, the price a 10x needs and the levels to watch.', 'card': 'What XRP did in its last three cycles, what a 10x needs and why the starting price matters.', 'lead': 'It has before. XRP gained more than 10x in all three cycles since 2017, but every run started at the very bottom of a bear market. The starting price matters more than the target.', 'ch': [(0, 'Could XRP 10x again?'), (27, 'How many XRP cycles did 10x?'), (80, 'Where XRP was on December 14'), (129, 'What a 10x needs'), (266, 'Is this bottom deep enough?'), (326, 'Are new XRP buyers showing up?'), (421, 'Support and resistance levels'), (490, 'The three steps to a 10x'), (579, 'My answer')],
  'body': """<h2>Every XRP cycle since 2017</h2>
<div class="scroll" tabindex="0" role="region" aria-label="XRP runs from bear market bottom to top"><table><thead><tr><th scope="col">Run started</th><th scope="col">Bottom</th><th scope="col">Top</th><th scope="col">Gain</th></tr></thead><tbody><tr><th scope="row">March 2017</th><td>$0.005</td><td>$2.75</td><td>510x</td></tr><tr><th scope="row">March 2020</th><td>$0.14</td><td>$1.83</td><td>13x</td></tr><tr><th scope="row">June 2022</th><td>$0.31</td><td>$3.55</td><td>11.6x</td></tr></tbody></table></div>
<p class="note">Measured on Bitstamp daily closes. Three runs is a small sample, so treat it as a pattern to watch, not a rule.</p>
<h2>The catch: all three started at the very bottom</h2><p>Each run began at the end of a bear market, not halfway down. The last two began after deeper drops than the one XRP had on December 14, when I recorded this.</p>
<div class="scroll" tabindex="0" role="region" aria-label="XRP bear market drops"><table><thead><tr><th scope="col">Bear market</th><th scope="col">Drop</th></tr></thead><tbody><tr><th scope="row">2018 to 2020</th><td>94.9%</td></tr><tr><th scope="row">2021 to 2022</th><td>83.2%</td></tr><tr><th scope="row">Since July 2025</th><td>78.7%</td></tr></tbody></table></div>
<p>If this bear market matched the last one, the bottom would be near $0.60. A 10x from there is about $6, not $7.57. XRP doesn't have to go there. It's why I don't assume $0.75 was the low.</p>
<h2>What a 10x would take</h2><p>I recorded this with XRP at $0.757, so a 10x is $7.57. With about 63.75 billion XRP in circulation, that's a market cap of roughly $482 billion. At the same supply, the record close of $3.55 is worth about $226 billion. So a 10x needs more than twice the money XRP had at its best.</p>
<h2>The three steps I'd want to see</h2><ol><li><b>Hold the December low at $0.647,</b> then close a week above $1.135. That's where I start taking the 10x talk more seriously.</li><li><b>Take back $1.84,</b> where XRP opened 2026.</li><li><b>Clear the old high at $3.55.</b> That alone is about 4.7 times the price in the video, and a 10x means doubling it again.</li></ol>
<h2>What would prove me wrong</h2><p>I said $0.75 didn't look like the bottom yet. A daily close above $0.846 would make me more bullish. A daily close under $0.734 would put $0.70 next. Those levels are from December 14, so check <a href="/xrp-news/">my current read on XRP</a> before you use them.</p>
<h2>Try your own target</h2><p>Put your coins and a price into the <a href="/xrp-calculator/">XRP calculator</a> to see what a 10x would mean for you.</p>"""},
 {'slug': 'is-5000-xrp-enough', 'id': '0nPMeljm0qc', 'yt': 'Is 5,000 XRP Enough? The $1M Math Needs $200 XRP', 'secs': 408, 'up': '2026-12-06T17:45:04-08:00',
  'h1': 'Is 5,000 XRP enough?', 'title': "Is 5,000 XRP Enough? The Math at $1, $10 and $200",
  'desc': "5,000 XRP puts you in about the top 10% of XRP wallets, but it needs $200 XRP to reach $1 million. See the math at each price and what matters more.",
  'card': 'Where 5,000 XRP ranks, what it is worth at each price and the XRP price it needs for $1 million.',
  'lead': "It's enough to matter, but not enough to retire on. 5,000 XRP ranks in about the top 10% of XRP wallets. For it to be worth $1 million, XRP would need to reach $200.",
  'ch': [(0, 'Is 5,000 XRP enough?'), (35, 'Where 5,000 XRP ranks among wallets'), (89, 'What it is worth at $1, $3.65 and $10'), (136, 'The market cap $10 XRP needs'), (171, 'Can 5,000 XRP make you a millionaire?'), (197, 'How long XRP took to make a new high'), (247, 'Why your average cost matters more'), (295, 'Where XRP was on December 6'), (325, 'What 5,000 XRP could be worth next'), (381, 'My answer in one line')],
  'body': """<h2>What 5,000 XRP is worth at each price</h2>
<div class="scroll" tabindex="0" role="region" aria-label="Value of 5,000 XRP"><table><thead><tr><th scope="col">XRP price</th><th scope="col">5,000 XRP</th><th scope="col">XRP market cap</th></tr></thead><tbody><tr><th scope="row">$0.77 (Dec 6)</th><td>$3,850</td><td>$49 billion</td></tr><tr><th scope="row">$1</th><td>$5,000</td><td>$64 billion</td></tr><tr><th scope="row">$3.65 (record)</th><td>$18,250</td><td>$232 billion</td></tr><tr><th scope="row">$10</th><td>$50,000</td><td>$635 billion</td></tr><tr><th scope="row">$200</th><td>$1,000,000</td><td>$12.7 trillion</td></tr></tbody></table></div>
<p class="note">Market cap uses the 63.5 billion XRP in circulation on December 6, 2026. When XRP set its record in July 2025, fewer coins were circulating, so its actual peak was about $212 billion.</p>
<h2>Where 5,000 XRP ranks</h2><p>The XRP Ledger had about 8.4 million funded accounts on December 4, 2026, and 86% of them held less than 1,000 XRP. On December 6, <a href="https://247wallst.com/investing/cryptocurrency/2026/12/16/how-much-xrp-do-you-need-to-be-in-the-top-1-5-and-10-of-wallets/" target="_blank" rel="noopener">the top 10% started at 2,061 XRP and the top 5% at 7,218</a>. So 5,000 sits between the two.</p><p>Exchanges hold coins for many customers in a few wallets, so this ranks accounts, not people. The cutoffs move a little every week. <a href="https://xrpscan.com/accounts" target="_blank" rel="noopener">XRPScan</a> has the live list.</p>
<h2>Your cost matters more than your coin count</h2><p>Picture two people who each hold 5,000 XRP. One paid $3.00 and the other paid $0.77. With XRP at $0.77, the first is down 74% and needs a 290% gain to break even. The second is up 30% if XRP reaches $1.</p><p>Same coins, completely different result. Before you buy more, work out your average cost and decide what you'd do in a big drop.</p>
<h2>Plan for years, and for drops of 80%</h2><p>XRP peaked in January 2018 and didn't beat that high until July 2025, about seven and a half years later. If an 80% drop would force you to sell, 5,000 is too many for you.</p>
<h2>Try your own number</h2><p>The <a href="/xrp-calculator/">XRP calculator</a> uses the live price and shows your profit at any target. For what's moving XRP now, see <a href="/xrp-news/">XRP news today</a>.</p>"""},
 {'slug': '10000-in-sp-500-to-1-million', 'id': 'fekSh9WVpXE', 'yt': 'Is $10,000 in the S&P 500 Enough to Reach $1 Million?', 'secs': 590, 'up': '2026-12-25T13:00:27-08:00',
  'h1': 'How long does $10,000 in the S&P 500 take to reach $1 million?', 'title': "$10,000 in the S&P 500: How Long to Reach $1 Million?",
  'desc': "$10,000 in the S&P 500 takes about 48 years to reach $1 million at 10% a year. Adding $500 a month cuts it to 28. See the math at 7%, 8.9% and 10%.",
  'card': 'How long it takes at 7%, 8.9% and 10% a year, and how much a monthly amount changes it.',
  'lead': "About 48 years at 10% a year if you never add another dollar. Add $500 a month and it's about 28 years. What you keep adding matters far more than the first $10,000.",
  'ch': [],
  'body': """<h2>Years to reach $1 million, starting with $10,000</h2>
<div class="scroll" tabindex="0" role="region" aria-label="Years to one million dollars"><table><thead><tr><th scope="col">You add each month</th><th scope="col">7% a year</th><th scope="col">8.9% a year</th><th scope="col">10% a year</th></tr></thead><tbody><tr><th scope="row">Nothing</th><td>68 years</td><td>54 years</td><td>48 years</td></tr><tr><th scope="row">$250</th><td>44 years</td><td>37 years</td><td>34 years</td></tr><tr><th scope="row">$500</th><td>36 years</td><td>30 years</td><td>28 years</td></tr><tr><th scope="row">$1,000</th><td>27 years</td><td>24 years</td><td>22 years</td></tr></tbody></table></div>
<p class="note">Compound growth with monthly deposits, before taxes and fees. About 10% is the S&amp;P 500's long-run average with dividends reinvested, and 8.9% is its price-only growth since early 1995. Neither is a promise. Check any row yourself with the <a href="https://www.investor.gov/financial-tools-calculators/calculators/compound-interest-calculator" target="_blank" rel="noopener">Investor.gov compound interest calculator</a>.</p>
<h2>The first $10,000 isn't what gets you there</h2><p>Start with nothing, add $500 a month at 10%, and you reach $1 million in about 30 years. Starting with $10,000 saves you less than two years. The monthly habit does the heavy lifting.</p>
<h2>The crashes you'd have to sit through</h2><ul><li><b>2000:</b> down 49%, and about seven years to get back on price alone.</li><li><b>2007:</b> down 57%, and about five and a half years.</li><li><b>2020:</b> down 34%, and back in about six months.</li><li><b>2022:</b> down 25%, and about two years.</li></ul><p>The size of the 2000, 2007 and 2022 drops matches <a href="https://www.statista.com/chart/amp/27616/length-and-depth-of-the-latest-s-p-500-bear-markets" target="_blank" rel="noopener">Statista&#39;s bear market chart</a>, and <a href="https://fortune.com/2022/07/14/how-long-bear-markets-last-investing-advice/" target="_blank" rel="noopener">Fortune</a> covers the 2020 drop.</p><p>Since 1995, about 11% of 10-year holds ended lower on price, before dividends. No 20-year hold did.</p>
<h2>A million later isn't a million today</h2><p>If prices rise 3% a year, $1 million in 28 years buys what about $437,000 buys now. If you want today's million, the goal has to be bigger.</p>
<h2>What the same $10,000 would need in XRP</h2><p>At $0.81, $10,000 bought about 12,400 XRP. That only becomes $1 million if XRP reaches about $81, roughly 22 times its record high. With the S&amp;P 500 you're betting on time. With XRP you're betting on a price nobody has seen. Try it in the <a href="/xrp-calculator/">XRP calculator</a>.</p>
<h2>Before you invest anything</h2><p>Deal with credit card debt and set aside emergency cash first. The worst time to sell is when you have to.</p>"""},
]
def clock(s): return f'{s // 60}:{s % 60:02d}'
def vthumb(v): return f'https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg'
for v in VIDEOS:
    vurl, watch = f'{SITE}/videos/{v["slug"]}/', f'https://www.youtube.com/watch?v={v["id"]}'
    vld = {'@type': 'VideoObject', '@id': vurl + '#video', 'name': v['yt'], 'description': v['desc'], 'thumbnailUrl': [vthumb(v)], 'uploadDate': v['up'],
           'duration': f'PT{v["secs"] // 60}M{v["secs"] % 60}S', 'embedUrl': f'https://www.youtube-nocookie.com/embed/{v["id"]}', 'url': vurl, 'publisher': {'@id': SITE + '/#org'}}
    others = ''.join(f'<li><a href="/videos/{o["slug"]}/">{e(o["h1"])}</a></li>' for o in VIDEOS if o is not v)
    chapters = '<h2>Jump to a part of the video</h2><ul>' + ''.join(f'<li><a href="{watch}&amp;t={s}s" {OUT}>{clock(s)}</a> {e(t)}</li>' for s, t in v['ch']) + '</ul>' if v['ch'] else ''
    page(f'/videos/{v["slug"]}/', v['title'] + " | Josh's Finance", v['desc'],
     f"""<div class="w top"><h1>{e(v['h1'])}</h1><p>{e(v['lead'])}</p></div>
<div class="w doc"><iframe class="yt" src="https://www.youtube-nocookie.com/embed/{v['id']}" title="{e(v['yt'])}" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
<p class="note">By <a href="/about/">Josh</a>. Video published {day(v['up'][:10], '%B %-d, %Y')}. For education, not financial advice.</p>
{v['body']}{chapters}<h2>Keep going</h2><ul>{others}<li><a href="/xrp-news/">XRP news today</a></li><li><a href="/free/">Free 7-day trading course</a></li></ul></div>""", extra=[vld])
vcards = '<div class="cgrid">' + ''.join(f'<article class="course"><img src="{vthumb(v)}" alt="" width="480" height="360" loading="lazy" style="aspect-ratio:16/9;object-fit:cover"><div><h3>{e(v["h1"])}</h3><p>{e(v["card"])}</p><a class="btn" href="/videos/{v["slug"]}/" aria-label="Watch: {e(v["h1"])}">Watch and read</a></div></article>' for v in VIDEOS) + '</div>'
page('/videos/', "Crypto & Stock Videos With the Math Written Out | Josh's Finance",
 "Josh's best crypto and stock videos, each with the full math, tables and key points written out so you can check the numbers yourself.",
 head('Videos, with the math written out', 'Each page has the video plus the numbers behind it, so you can check them yourself.') +
 f"""<section class="flush"><div class="w">{vcards}<p class="note">New videos go up on <a href="https://www.youtube.com/@JoshsFinance" {OUT}>YouTube</a> first.</p></div></section>""", kind='CollectionPage')

# ---------- 404, sitemap ----------
open(ROOT + '/404.html', 'w').write('''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | Josh's Finance</title><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css?v=8"></head>
<body><main class="w top"><h1>Page not found</h1><p>That page isn't here. Try the <a href="/">home page</a>, <a href="/news/">today's news</a> or <a href="/markets/">live prices</a>.</p></main></body></html>
''')
news_day = (NEWS['updated'] or EDITED)[:10]
urls = [('/', news_day), ('/about/', EDITED), ('/news/', news_day), ('/markets/', EDITED), ('/xrp-calculator/', EDITED), *([('/xrp-news/', XRP_DAY)] if XD else []), ('/videos/', EDITED), *[(f'/videos/{v["slug"]}/', EDITED) for v in VIDEOS], ('/partners/', EDITED), ('/ai/', news_day), ('/free/', EDITED), ('/courses/', EDITED), ('/contact/', EDITED), ('/privacy/', EDITED), ('/terms/', EDITED), ('/disclaimer/', EDITED)]
open(ROOT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
print('built', len(urls), 'pages')
if os.path.exists(f'{ROOT}/newsletter/issues'):
    import subprocess, sys  # newsletter pages share this header and footer, and add their own sitemap lines
    subprocess.run([sys.executable, f'{ROOT}/scripts/newsletter.py'], check=True)
