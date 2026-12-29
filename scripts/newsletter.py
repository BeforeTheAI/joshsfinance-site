#!/usr/bin/env python3
"""Builds the free weekly newsletter for this site: python3 scripts/newsletter.py [--check FILE]
Input : newsletter/issues/YYYY-MM-DD.json (Sunday letters, and Wednesday updates with "kind": "midweek"; the format is in joshs-finance-automations/tools/newsletter/README.md)
Output: /newsletter/ (sign-up page), /newsletter/YYYY-MM-DD/ (each issue), newsletter/latest.json and midweek.json (what the email sender picks up), sitemap lines.
The same file is used on joshsfinance.com, beforethetrade.com and beforetheai.com. CNAME decides the brand."""
import glob, hashlib, html, json, os, re, sys
from datetime import date, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = open(f'{ROOT}/CNAME').read().strip()
SITE = 'https://' + HOST
e = lambda s: html.escape(str(s), quote=True)
OUT = 'target="_blank" rel="noopener"'
YT = 'https://www.youtube.com/@JoshsFinance'
RISK = 'For education and entertainment only. Not financial advice. Trading and investing involve risk, including the loss of money. Do your own research.'
JOSH_TRADE = ("Josh runs the Josh's Finance YouTube channel. He has a Master's in Business Analytics and more than ten years in crypto, stocks and traditional markets. He likes charts and data, and he doesn't like hype.",
              [('64,000+', 'YouTube subscribers'), ('10+ years', 'in the markets'), ("Master's", 'in Business Analytics')])
B = {
'joshsfinance.com': dict(
  key='jf', brand="Josh's Finance", name='The Weekly Market Update', shell='contact/index.html', js='<script src="/app.js?v=6" defer></script>', slash='/',
  ink='#0a0e1c', acc='#ff9447', accd='#a84604', soft='#fff4ea', paper='#ffffff', onacc='#1a0d02', font='Montserrat,system-ui,sans-serif',
  eyebrow="The free Sunday letter from Josh's Finance", h1='Know the levels', h1b='before Monday does.',
  lead='A free email every Sunday with the crypto and stock levels that matter, the week’s calendar and what would prove each idea wrong. You start Monday with a plan instead of a feeling.',
  dots=['Free', 'Every Sunday', 'About 5 minutes', 'Bitcoin, XRP and stocks'],
  pdf='The 15-Minute Market Prep', file='/newsletter/15-minute-market-prep.pdf', pdfline='a 7-page workbook with a level map, a calendar and five AI prompts',
  look=['A plan you can use, not a pile of links', 'Sign up and the workbook comes first. It walks you through a 15-minute Sunday routine: check the calendar, mark two levels, write both sides and decide what would prove you wrong.', 'Then each Sunday’s letter fills in the hard part for Bitcoin, XRP, Ethereum and the big indexes, so you can compare it with your own chart.'],
  inside=[('The week', ['What moved markets', 'Where prices closed']), ('The levels', ['Support and resistance for BTC, ETH and XRP', 'S&P 500 and Nasdaq-100', 'What would prove it wrong']), ('What’s next', ['Fed, inflation and jobs dates', 'Stocks to watch', 'One thing to do before Monday'])],
  about=JOSH_TRADE, sources='price data and scheduled reports', disc='BeforeTheTrade', invite='https://discord.gg/beforethetrade', mid='Short-term levels, dates that could move the market, our recent wins and new videos', skool='https://www.skool.com/beforethetrade-6948/about', next=('Learn to read the chart yourself', 'The free BeforeTheTrade community has beginner lessons, a 7-day chart challenge and 6 TradingView indicators.', 'Join the free Skool'),
  faq=[('Is this financial advice?', 'No. It’s education. The letter shows levels and scheduled events and gives both sides. What you do with your money is your decision.'), ('Do I need to trade to use it?', 'No. Plenty of people just want to know what moved Bitcoin or the S&P 500 and what’s coming next.')],
  final=('Next Sunday,', 'have a plan.'), risk=RISK, seo=('Free Weekly Market Update: Bitcoin, XRP & Stock Levels', 'Get a free Sunday email with Bitcoin, XRP and stock levels, the economic calendar and what to watch. Includes the 15-Minute Market Prep PDF.')),
'beforethetrade.com': dict(
  key='btt', brand='BeforeTheTrade', name='The Sunday Trade Plan', shell='contact/index.html', js='<script src="/signup.js?v=3" defer></script>', slash='/',
  ink='#04150c', acc='#3dff84', accd='#0b7a3b', soft='#ecfbf2', paper='#ffffff', onacc='#04150c', font='"Helvetica Neue",Arial,sans-serif',
  eyebrow='The free Sunday letter from BeforeTheTrade', h1='Plan the trade', h1b='before you’re in it.',
  lead='Every Sunday you get a few stock setups with the price that confirms each one, the price that kills it and the chart skill behind it. Practice the plan on paper before you risk a dollar.',
  dots=['Free', 'Every Sunday', 'About 5 minutes', 'Beginner friendly'],
  pdf='The Pre-Trade Chart Checklist', file='/newsletter/pre-trade-chart-checklist.pdf', pdfline='10 checks to run before you buy any stock, plus 6 AI prompts',
  look=['The checklist first, then a new plan each week', 'The PDF is the routine: trend, levels, volume, stop, size, reward and the earnings date. If you can’t tick a box, you wait.', 'The Sunday letter shows that routine on real charts, so you learn what a finished plan looks like and why some setups get skipped.'],
  inside=[('The setups', ['Stocks near a level that matters', 'The price that confirms it', 'The price that proves it wrong']), ('The skill', ['One chart lesson from this week', 'How to spot it on your own chart', 'The mistake most people make']), ('The homework', ['Dates that could move your trade', 'One AI prompt to test your idea', 'A 10-minute paper-trade task'])],
  about=JOSH_TRADE, sources='price data and scheduled reports', disc='BeforeTheTrade', invite='https://discord.gg/beforethetrade', mid='Recent wins with the prices to prove them, stocks near a level and the dates that matter', skool='https://www.skool.com/beforethetrade-6948/about', next=('Post your plan and get feedback', 'The free BeforeTheTrade community has beginner lessons, a 7-day chart reading challenge and other people practicing the same thing.', 'Join the free Skool'),
  faq=[('Are these trade alerts?', 'No. They’re study examples. Each one shows how a plan is built, including where it fails. Nothing in the letter tells you to buy or sell.'), ('I’m a complete beginner. Will I follow it?', 'Yes. Terms are explained the first time they’re used, and every letter teaches one skill.')],
  final=('Your next trade', 'deserves a plan.'), risk=RISK, seo=('Free Sunday Trade Plan: Stock Setups for Beginners', 'A free Sunday email with stock setups to study, the price that proves each one wrong and one chart skill. Includes the Pre-Trade Chart Checklist PDF.')),
'beforetheai.com': dict(
  key='btai', brand='BeforeTheAI', name='The AI Week', shell='contact.html', js='<script src="/signup.js?v=1" defer></script>', slash='',
  ink='#14103a', acc='#b79cff', accd='#6d28d9', soft='#f4f0ff', paper='#ffffff', onacc='#14103a', font='Montserrat,Arial,sans-serif',
  eyebrow='The free Sunday letter from BeforeTheAI', h1='The AI news that matters.', h1b='And what to do with it.',
  lead='AI moves too fast to follow every day. Every Sunday you get what launched, what it changes for normal people and one thing to try, in plain English.',
  dots=['Free', 'Every Sunday', 'About 5 minutes', 'No coding'],
  pdf='50 Claude Prompts for Your Job', file='/newsletter/50-claude-prompts.pdf', pdfline='copy-paste prompts for email, planning, research, spreadsheets and your career',
  look=['Prompts today, the news on Sunday', 'The PDF gives you 50 prompts you can use at work right away, with free Claude or ChatGPT. Fill in the brackets and go.', 'Then the Sunday letter keeps you current without the noise: a few stories, why each one matters and one prompt to try that week.'],
  inside=[('What happened', ['The launches worth knowing', 'Business and law in plain English']), ('Why it matters', ['What changes for you', 'What’s hype and what’s ready to use']), ('Try it', ['One copy-paste prompt', 'One AI term explained', 'What to watch next week'])],
  about=('Josh makes the BeforeTheAI YouTube channel, where he shows how to put tools like Claude and ChatGPT to work step by step. He’s an AWS Certified AI Practitioner and AI Business Strategist.', [('77', 'free videos'), ('2', 'AWS AI certifications'), ("Master's", 'in Business Analytics')]),
  sources='company announcements and news reports', disc='BeforeTheAI', invite='https://discord.gg/yJK9hEMFnp', mid='One quick build to try, AI dates to watch and our newest videos', skool='https://www.skool.com/beforetheai-6063/about', next=('Build something with it', 'The free BeforeTheAI community has a 7-day challenge where you build your own AI assistant, with no coding.', 'Join the free Skool'),
  faq=[('Do I need to pay for an AI tool?', 'No. The prompts work with the free versions of Claude and ChatGPT. If something needs a paid plan, the letter says so.'), ('I’m new to AI. Is this for me?', 'Yes. It’s written for people with a job to do, not for developers.')],
  final=('Stop scrolling.', 'Get it in plain English.'), risk='BeforeTheAI is independent. It is not affiliated with or endorsed by Anthropic, OpenAI or any company it covers. Product names belong to their owners.', seo=('The AI Week: Free AI Newsletter in Plain English', 'A free Sunday email with the AI news that matters, what it means for you and one prompt to try. Includes the 50 Claude Prompts for Your Job PDF.')),
}[HOST]
SENDER = f'josh@{HOST}'
JF_LINKS = [('YouTube', YT), ('Skool', None), ('Discord', '/discord/'), ('X', 'https://x.com/joshs_finance'), ('TikTok', 'https://www.tiktok.com/@joshs_finance'), ('Instagram', 'https://www.instagram.com/joshs_finance'), ('Facebook', 'https://www.facebook.com/JoshsFinance'), ('News', '/news/')]
SIGN = {'jf': ("Josh's Finance", '64,000+ on YouTube · 10+ years in the markets', JF_LINKS),
        'btt': ('BeforeTheTrade', '64,000+ on YouTube · 10+ years in the markets', [x for x in JF_LINKS if x[0] in ('YouTube', 'Skool', 'Discord', 'X', 'News')]),
        'btai': ('BeforeTheAI', 'AWS Certified AI Practitioner · AI tutorials on YouTube', [('YouTube', 'https://www.youtube.com/@BeforeTheAI'), ('Skool', None), ('Discord', '/discord/'), ('Instagram', 'https://www.instagram.com/beforetheai'), ('News', '/news')])}[B['key']]
def link(name, u):
    """The email's click counter only opens the sites on the allowed list, so social links go through a short page on our own site."""
    if u is None: return B['skool']
    if u.startswith('/'): return SITE + u
    return u if 'youtube.com' in u else f'{SITE}/go/{name.lower()}/'
def md(s, link):
    s = e(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return re.sub(r'\[([^\]]+)\]\((https://[^)\s]+)\)', lambda m: link(m[2], m[1]), s)
web = lambda s: md(s, lambda u, t: f'<a href="{u}"' + ('' if HOST in u else ' ' + OUT) + f'>{t}</a>')
mail = lambda s: md(s, lambda u, t: f'<a href="{u}" style="color:{B["accd"]}">{t}</a>')
nice = lambda d: date.fromisoformat(d).strftime('%B %-d, %Y')

# ---------- checks: a bad issue must never reach the email list ----------
def check(i, path=''):
    bad = []
    for k in ('date', *(() if i.get('kind') == 'midweek' else ('no',)), 'title', 'subject', 'preheader', 'intro', 'asof', 'sections'):
        if not i.get(k): bad.append(f'missing {k}')
    if bad: return bad
    d = date.fromisoformat(i['date'])
    if d.weekday() != (2 if MID(i) else 6): bad.append('date is not a ' + ('Wednesday' if MID(i) else 'Sunday'))
    if path and os.path.basename(path)[:10] != i['date']: bad.append('file name and date differ')
    if len(i['subject']) > 70: bad.append('subject over 70 characters')
    text = json.dumps(i, ensure_ascii=False)
    if re.search(r'\bTBD\b|\bTODO\b|lorem|n/a\b|\{\{|XX+\b|\[(?:insert|date|price|ticker name)', text, re.I): bad.append('placeholder text left in')
    # same list as SAFE in the Worker: the email's click counter only opens these sites
    for h in re.findall(r'\]\((https?://[^/)\s]+)', text):
        if not re.match(r'https://([\w-]+\.)*(joshsfinance\.com|beforethetrade\.com|beforetheai\.com|skool\.com|youtube\.com|youtu\.be|claude\.ai|anthropic\.com|openai\.com|chatgpt\.com|federalreserve\.gov|bls\.gov|bea\.gov|sec\.gov|tradingview\.com|cnbc\.com|reuters\.com|apnews\.com|theverge\.com|techcrunch\.com)$', h): bad.append(f'link not on the allowed list: {h}')
    if '—' in text: bad.append('em dash in the text')
    if re.search(r'guarantee|risk[- ]free|can.t lose|buy now|sell now|to the moon', text, re.I): bad.append('hype or advice wording')
    words = len(re.sub(r'[^\w\s]', ' ', ' '.join(flat(i))).split())
    low, high = (200, 800) if MID(i) else (300, 1100)
    if not low <= words <= high: bad.append(f'{words} words (needs {low} to {high})')
    if not 4 <= len(i['sections']) <= 9: bad.append('needs 4 to 9 sections')
    kinds = [s['kind'] for s in i['sections']]
    if not MID(i) and 'table' not in kinds: bad.append('needs at least one table')
    if MID(i):
        if 'videos' not in kinds: bad.append('needs a videos section')
        if 'skool' not in kinds: bad.append('needs a skool section')
        for s in i['sections']:
            if s['kind'] == 'videos' and not all(re.fullmatch(r'[\w-]{11}', v.get('id', '')) and v.get('title') and v.get('why') for v in s['items']): bad.append('each video needs id, title and why')
            if s['kind'] == 'wins':
                if not 3 <= len(s['rows']) <= 6: bad.append('wins needs 3 to 6 rows')
                if not int(s.get('closed', 0)) > len(s['rows']): bad.append('wins needs "closed": how many alerts closed that week')
                for r in s['rows']:
                    try:
                        a, b, o, c = float(r['entry']), float(r['exit']), datetime.fromisoformat(r['opened']), datetime.fromisoformat(r['closed'])
                        if not (r['pl'] > 0 and b > a and abs((b / a - 1) * 100 - r['pl']) < .75): bad.append(f'{r["name"]}: the prices do not give {r["pl"]}%')
                        if not (o < c and 0 <= (d - c.date()).days <= 14): bad.append(f'{r["name"]}: check the dates')
                    except (KeyError, ValueError, TypeError): bad.append(f'wins row needs name, pl, entry, exit, opened, closed: {r}')
            if s['kind'] == 'outlook':
                if not 2 <= len(s['items']) <= 4: bad.append('outlook needs 2 to 4 markets')
                for m in s['items']:
                    try:
                        v = [money(m[k]) for k in ('down', 'support', 'price', 'resist', 'up')]
                        if not v[0] < v[1] < v[2] < v[3] < v[4]: bad.append(f'{m["name"]}: levels must go down < support < price < resist < up')
                    except (KeyError, ValueError): bad.append(f'outlook item needs name, price, support, down, resist, up: {m}')
            if s['kind'] == 'catalysts':
                ds = [x.get('date', '') for x in s['items']]
                if not 3 <= len(ds) <= 6 or ds != sorted(ds) or not all(x.get('what') and x.get('why') for x in s['items']): bad.append('catalysts needs 3 to 6 items in date order, each with date, what and why')
                if any(x <= i['date'] for x in ds): bad.append('catalysts must be after the send date')
        if 'catalysts' not in kinds: bad.append('needs a catalysts section')
        if B['key'] != 'btai' and 'outlook' not in kinds: bad.append('needs an outlook section')
        # Never a win rate: a good week shown without the bad months would mislead people.
        if re.search(r'win rate|winning percentage|\d+\s*%\s*(of (our|the|all) |winners|wins)|\d+ (out )?of (our )?(last )?\d+ (closed )?(alerts|trades)', text, re.I): bad.append('win rates are not used in these emails')
    for s in i['sections']:
        if s['kind'] not in ('text', 'bullets', 'table', 'prompt', 'videos', 'wins', 'outlook', 'catalysts', 'skool') or not s.get('h'): bad.append(f'bad section {s.get("h")}')
        if s['kind'] == 'table' and any(len(r) != len(s['cols']) for r in s['rows']): bad.append(f'uneven table: {s["h"]}')
        if s['kind'] == 'table' and len(s['cols']) > 4: bad.append(f'table too wide for a phone: {s["h"]}')
    return bad
MID = lambda i: i.get('kind') == 'midweek'
WINS = lambda s: f'These are winners we picked from the {s["closed"]} alerts that closed last week. Other alerts lost money. Each result is the price change the alert reported, not anyone’s account balance, and your own fees, slippage and taxes would change it. Past results don’t tell you what comes next.'
DISCORD = SITE + '/discord/'
money = lambda x: float(str(x).replace('$', '').replace(',', ''))
def price(x):  # an alert price: $12.30, $440.45, $0.8004
    return '$' + (f'{float(x):,.2f}' if float(x) >= 1 else str(x))
def day(x, clock=False):
    x = datetime.fromisoformat(x); return x.strftime('%b %-d') + (x.strftime(', %-I:%M %p') if clock else '')
def prep(s):
    """wins, outlook and catalysts become a picture plus a plain table or list, so nothing is lost when a mail app blocks images."""
    if s['kind'] == 'wins':
        return {**s, 'cols': ['Alert', 'Buy alert', 'Sell alert', 'Result'], 'rows': [[r['name'], price(r['entry']) + ', ' + day(r['opened']).replace(' ', '\u00a0'), price(r['exit']) + ', ' + day(r['closed']).replace(' ', '\u00a0'), f'**+{r["pl"]:.2f}%**'] for r in s['rows']]}
    if s['kind'] == 'outlook':
        return {**s, 'items': [f'**{m["name"]}, {m["price"]}.** Above {m["resist"]}, the next level is {m["up"]}. Below {m["support"]}, it’s {m["down"]}.' + (' ' + m['note'] if m.get('note') else '') for m in s['items']]}
    if s['kind'] == 'catalysts':
        return {**s, 'cols': ['When (ET)', 'What', 'Why it matters'], 'rows': [[date.fromisoformat(x['date']).strftime('%b\u00a0%-d') + (f', {x["time"]}'.replace(' AM', '\u00a0AM').replace(' PM', '\u00a0PM') if x.get('time') else ''), x['what'], x['why']] for x in s['items']], 'items': []}
    return s
def pic(s):
    """(address, description, width, height) of the drawn picture for a section, or None."""
    if s['kind'] not in ('wins', 'outlook'): return None
    data = max(s['rows'], key=lambda r: r['pl']) if s['kind'] == 'wins' else s['items']
    h = 600 if s['kind'] == 'wins' else 40 + 290 * len(data)
    rel = f'newsletter/img/{s["kind"]}-{hashlib.sha1((DRAW + json.dumps(data, sort_keys=True)).encode()).hexdigest()[:10]}.png'
    if not os.path.exists(f'{ROOT}/{rel}'): draw(s['kind'], data, h, f'{ROOT}/{rel}')
    alt = (f'{data["name"]}: buy alert at {price(data["entry"])} on {day(data["opened"], 1)} Eastern, sell alert at {price(data["exit"])} on {day(data["closed"], 1)}, up {data["pl"]:.2f}%' if s['kind'] == 'wins'
           else 'Level map. ' + ' '.join(f'{m["name"]} {m["price"]}, support {m["support"]}, resistance {m["resist"]}.' for m in data))
    return f'{SITE}/{rel}', alt, 1120, h
DRAW = '2'  # raise this after changing the drawing below, so pictures are made again
def draw(kind, data, H, path):
    from PIL import Image, ImageDraw, ImageFont
    f = lambda n, z: ImageFont.truetype(f'{ROOT}/scripts/fonts/BarlowCondensed_{"700Bold" if n else "600SemiBold"}.ttf', z)
    W, G, R, SUB = 1120, '#2fe37a', '#ff6b6b', '#c4cad8'
    im = Image.new('RGB', (W, H), B['ink']); d = ImageDraw.Draw(im)
    def t(x, y, s, z, c='#ffffff', bold=1, a='ls', w=None):
        while w and d.textlength(s, font=f(bold, z)) > w: z -= 2
        d.text((x, y), s, font=f(bold, z), fill=c, anchor=a)
    if kind == 'wins':
        t(56, 108, data['name'], 76, w=620); t(W - 56, 108, f'+{data["pl"]:.2f}%', 104, G, a='rs')
        for x, h, p, when, c in ((56, 'BUY ALERT', data['entry'], data['opened'], '#ffffff'), (W - 56 - 440, 'SELL ALERT', data['exit'], data['closed'], G)):
            d.rounded_rectangle((x, 170, x + 440, 470), 18, outline=c, width=4)
            t(x + 34, 232, h, 46, SUB); t(x + 34, 342, price(p), 104, c, w=372); t(x + 34, 424, day(when, 1) + ' ET', 46, '#ffffff', 0, w=372)
        d.line((520, 320, 588, 320), fill='#ffffff', width=8); d.polygon([(584, 298), (612, 320), (584, 342)], fill='#ffffff')
        t(56, 548, 'From our alert log. Price change only, before fees. Not a typical result.', 42, SUB, 0, w=W - 112)
    else:
        for n, m in enumerate(data):
            y = 20 + 290 * n; lo, p, hi = money(m['support']), money(m['price']), money(m['resist'])
            if n: d.line((56, y, W - 56, y), fill='#3a4157', width=2)
            t(56, y + 74, m['name'], 64); t(W - 56, y + 74, m['price'], 64, a='rs')
            d.rounded_rectangle((56, y + 116, W - 56, y + 134), 9, fill='#4a5168'); d.rounded_rectangle((56, y + 104, 70, y + 146), 5, fill=R); d.rounded_rectangle((W - 70, y + 104, W - 56, y + 146), 5, fill=G)
            x = 84 + (W - 168) * (p - lo) / (hi - lo); d.ellipse((x - 22, y + 103, x + 22, y + 147), fill='#ffffff', outline=B['ink'], width=5)
            t(56, y + 204, 'Below ' + m['support'], 50, R); t(56, y + 256, 'next ' + m['down'], 46, SUB, 0)
            t(W - 56, y + 204, 'Above ' + m['resist'], 50, G, a='rs'); t(W - 56, y + 256, 'next ' + m['up'], 46, SUB, 0, 'rs')
    os.makedirs(os.path.dirname(path), exist_ok=True); im.quantize(64).save(path, optimize=True)
def flat(x):
    if isinstance(x, dict): return [t for k, v in x.items() if k != 'kind' for t in flat(v)]
    if isinstance(x, list): return [t for v in x for t in flat(v)]
    return [str(x)]

# ---------- issue as a web page ----------
def table(s, f):
    return (f'<div class="nl-t" tabindex="0" role="region" aria-label="{e(s["h"])}"><table><thead><tr>' + ''.join(f'<th scope="col">{e(c)}</th>' for c in s['cols']) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<{"th scope=row" if n == 0 else "td"}>{f(c)}</{"th" if n == 0 else "td"}>' for n, c in enumerate(r)) + '</tr>' for r in s['rows']) + '</tbody></table></div>')
def sec(s):
    im = pic(s); s = prep(s)
    out = f'<h2>{e(s["h"])}</h2>' + ''.join(f'<p>{web(p)}</p>' for p in s.get('p', []))
    if im: out += f'<p><img src="{im[0].replace(SITE, "")}" alt="{e(im[1])}" width="{im[2]}" height="{im[3]}" loading="lazy" style="display:block;width:100%;max-width:680px;height:auto;border-radius:10px"></p>'
    if s['kind'] in ('bullets', 'outlook'): out += '<ul>' + ''.join(f'<li>{web(b)}</li>' for b in s['items']) + '</ul>'
    if s['kind'] in ('table', 'wins', 'catalysts'): out += table(s, web)
    if s['kind'] == 'wins': out += f'<p class="nl-n">{WINS(s)}</p>'
    if s['kind'] == 'videos': out += '<div class="nl-vids">' + ''.join(f'<a href="https://www.youtube.com/watch?v={v["id"]}" {OUT}><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><b>{e(v["title"])}</b><span>{e(v["why"])}</span></a>' for v in s['items']) + '</div>'
    if s['kind'] == 'skool': out += f'<p><a class="nl-btn" href="{B["skool"]}" {OUT}>{e(s.get("button", B["next"][2]))}</a></p><p>Prefer to chat? <a href="/discord/">Join the free {B["disc"]} Discord</a>.</p>'
    if s['kind'] == 'prompt': out += f'<pre tabindex="0">{e(s["prompt"])}</pre>'
    return out + (f'<p class="nl-n">{web(s["note"])}</p>' if s.get('note') else '')
def tiles(i): return '<dl class="nl-tiles">' + ''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in i['tiles']) + '</dl>' if i.get('tiles') else ''
def form(n, head, src):
    return f'''<div class="nl-form" id="get{n}"><form data-signup data-list="news" data-src="{src}" data-label="newsletter" novalidate><h2>{head}</h2><p>You get <b>{e(B['pdf'])}</b> by email right away, then the letter every Sunday and a short update every Wednesday.</p>
<label for="nn{n}">First name</label><input id="nn{n}" name="name" autocomplete="given-name" required><label for="ne{n}">Email</label><input id="ne{n}" name="email" type="email" autocomplete="email" placeholder="you@email.com" required>
<input class="nl-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button type="submit">Send me the free PDF</button><p class="err nl-err" role="alert"></p>
<p class="nl-fine">Free. Unsubscribe with one click. We never sell your email. See the <a href="/privacy{B['slash']}">privacy policy</a>.</p></form>
<div class="done" role="status" hidden><h2>Check your inbox.</h2><p>Your PDF is on its way from {SENDER}. If you don’t see it in a few minutes, look in Promotions or Spam and drag it to your main inbox so Sunday’s letter lands there too.</p><a class="nl-btn" href="{B['skool']}" {OUT}>{e(B['next'][2])}</a></div></div>'''
def shell(url, title, desc, body, ld, og=None):
    t = open(f'{ROOT}/{B["shell"]}').read()
    t = re.sub(r'(<body[^>]*>.*?)<main.*</main>', lambda m: m[1] + body, t, count=1, flags=re.S)
    t = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(title)}</title>', t, flags=re.S)
    for a, k, v in (('name', 'description', desc), ('property', 'og:title', title), ('property', 'og:description', desc), ('property', 'og:url', url), ('property', 'og:image', f'{SITE}/newsletter/og.jpg'), ('property', 'og:image:alt', B['name'])):
        t = re.sub(rf'<meta {a}="{k}" content="[^"]*">', lambda m: f'<meta {a}="{k}" content="{e(v)}">', t)
    t = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', t)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False).replace('<', '\\u003c') + '</script>', t, flags=re.S)
    t = t.replace(' aria-current=page', '').replace(' aria-current="page"', '')
    t = re.sub(r'\n?<script src="/(contact|app|signup)\.js[^"]*" defer></script>', '', t)
    style = f':root{{--nl-ink:{B["ink"]};--nl-a:{B["acc"]};--nl-d:{B["accd"]};--nl-s:{B["soft"]};--nl-on:{B["onacc"]};--nl-f:{B["font"]}}}'
    t = t.replace('</head>', f'<link rel="stylesheet" href="/newsletter/newsletter.css?v=2">\n<style>{style}</style>\n{B["js"]}\n</head>')
    return t
def save(rel, text):
    p = f'{ROOT}/{rel}'; os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p) or open(p).read() != text: open(p, 'w').write(text)
ORG = {'@type': 'Organization', '@id': f'{SITE}/#org', 'name': B['brand'], 'url': f'{SITE}/', 'logo': f'{SITE}/apple-touch-icon.png', 'email': SENDER}
label = lambda i: 'Midweek update' if MID(i) else f'No. {i["no"]}'
def issue_page(i):
    url = f'{SITE}/newsletter/{i["date"]}/'
    body = f'''<main id="main" class="nl"><div class="nl-w nl-doc"><p class="nl-crumb"><a href="/newsletter/">{e(B['name'])}</a> · {label(i)} · {nice(i['date'])}</p><h1>{e(i['title'])}</h1>{''.join(f'<p class="nl-lead">{web(p)}</p>' for p in i['intro'])}{tiles(i)}<p class="nl-n">{e(i['asof'])}</p>
{''.join(map(sec, i['sections']))}<p class="nl-n">{e(B['risk'])}</p></div><section class="nl-end"><div class="nl-w nl-two"><div><h2 class="nl-big">Get the next one <span>by email.</span></h2><p>{e(B['lead'])}</p></div>{form(1, 'Get it every Sunday', 'issue')}</div></section></main>'''
    art = {'@type': 'Article', 'headline': i['title'], 'datePublished': i['date'], 'dateModified': i['date'], 'url': url, 'image': f'{SITE}/newsletter/og.jpg', 'author': {'@type': 'Organization', 'name': B['brand'], 'url': f'{SITE}/'}, 'publisher': {'@id': f'{SITE}/#org'}, 'isPartOf': {'@type': 'Periodical', 'name': B['name']}}
    return shell(url, f'{i["title"]} | {B["name"]}', i['preheader'], body, [ORG, art])
def landing(issues):
    i = next(x for x in issues if not MID(x)); first = next(s for s in i['sections'] if s['kind'] == 'table')
    n = 0; cols = ''
    for part, items in B['inside']:
        cols += f'<div><h3>{e(part)}</h3><ol start="{n + 1}">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ol></div>'; n += len(items)
    past = ''.join(f'<li><a href="/newsletter/{x["date"]}/">{e(x["title"])}</a><span>{label(x)} · {nice(x["date"])}</span></li>' for x in issues[:12])
    faq = B['faq'] + [('What does it cost?', 'Nothing. The letter and the PDF are free and there’s no card to enter.'), ('How do I stop it?', f'Click unsubscribe at the bottom of any letter, or reply “unsubscribe”. You’re off the list right away.')]
    how = [('Two emails a week.', 'The full letter comes on Sunday afternoon and a short update on Wednesday evening, Eastern time. The PDF comes as soon as you join.'),
           ('AI helps put it together.', f'AI tools draft each letter from {B["sources"]}, and automatic checks run before it’s sent. AI can make mistakes, so each issue says when its facts were gathered.'),
           ('If it can’t be confirmed, it’s left out.', 'You’ll see fewer stories some weeks. If something turns out wrong, the next letter corrects it.'),
           ('Why it’s free.', 'Some readers later join a paid community. You’ll see invites to the free one, and it’s always clear what’s ours.')]
    body = f'''<main id="main" class="nl"><div class="nl-mast"><div class="nl-w"><b>{e(B['name'])}</b><span>Free · Sundays and Wednesdays</span></div></div>
<div class="nl-w nl-two nl-hero"><div><p class="nl-eye">{e(B['eyebrow'])}</p><h1 class="nl-big">{e(B['h1'])} <span>{e(B['h1b'])}</span></h1><p class="nl-lead">{e(B['lead'])}</p><ul class="nl-dots">{''.join(f'<li>{e(d)}</li>' for d in B['dots'])}</ul></div>{form(1, 'Get the free PDF and the Sunday letter', 'newsletter')}</div>
<section class="nl-soft"><div class="nl-w nl-look"><div class="nl-pages"><img src="/newsletter/page.webp" width="680" height="880" alt="A page from {e(B['pdf'])}" loading="lazy"><img src="/newsletter/cover.webp" width="680" height="880" alt="Cover of {e(B['pdf'])}" loading="lazy"></div><div><p class="nl-tag">What you get first</p><h2>{e(B['look'][0])}</h2><p>{e(B['look'][1])}</p><p>{e(B['look'][2])}</p><a class="nl-btn" href="#get1">Send me the PDF</a></div></div></section>
<section><div class="nl-w"><p class="nl-tag">From the latest letter</p><h2>{e(first['h'])}</h2><p class="nl-sub">This is the real table from No. {i['no']}, dated {nice(i['date'])}.</p>{table(first, web)}<p class="nl-n">{e(i['asof'])} {e(B['risk']) if B['key'] != 'btai' else ''}</p><p><a class="nl-more" href="/newsletter/{i['date']}/">Read the whole letter</a></p></div></section>
<section class="nl-soft"><div class="nl-w"><p class="nl-tag">Every Sunday</p><h2>What’s inside each letter</h2><div class="nl-in">{cols}</div><p class="nl-n nl-mid"><b>Plus a short Wednesday email.</b> {e(B['mid'])}.</p></div></section>
<section><div class="nl-w"><h2>Who’s behind it</h2><p class="nl-sub">{e(B['about'][0])}</p><dl class="nl-tiles">{''.join(f'<div><dt>{e(b)}</dt><dd>{e(a)}</dd></div>' for a, b in B['about'][1])}</dl></div></section>
<section class="nl-soft"><div class="nl-w"><h2>How the letter works</h2><div class="nl-how">{''.join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in how)}</div></div></section>
<section><div class="nl-w nl-qa"><div><h2>Questions</h2>{''.join(f'<details><summary>{e(a)}</summary><p>{e(b)}</p></details>' for a, b in faq)}</div><div><h2>Past letters</h2><ul class="nl-past">{past}</ul></div></div></section>
<section class="nl-end"><div class="nl-w nl-two"><div><h2 class="nl-big">{e(B['final'][0])} <span>{e(B['final'][1])}</span></h2><p>Get {e(B['pdf'])} now: {e(B['pdfline'])}. The next letter lands Sunday.</p></div>{form(2, 'Start with the free PDF', 'newsletter-end')}</div></section>
<div class="nl-w"><p class="nl-n nl-last">{e(B['risk'])}</p></div></main>'''
    ld = [ORG, {'@type': 'WebPage', 'url': f'{SITE}/newsletter/', 'name': B['seo'][0], 'description': B['seo'][1], 'publisher': {'@id': f'{SITE}/#org'}},
          {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in faq]}]
    return shell(f'{SITE}/newsletter/', f'{B["seo"][0]} | {B["brand"]}', B['seo'][1], body, ld)

# ---------- the email (tables and inline styles, so it looks right in Gmail and Outlook) ----------
F = "font-family:Arial,Helvetica,sans-serif"
def etable(s):
    side = 5 if len(s['cols']) > 3 else 8  # four columns have to fit a phone
    th = f'style="{F};background:{B["ink"]};color:#ffffff;font-size:13px;text-align:left;padding:9px {side}px"'
    td = f'style="{F};font-size:14px;line-height:1.4;color:#22263a;padding:9px {side}px;border-bottom:1px solid #dfe2ec;vertical-align:top"'
    return ('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin:0 0 14px"><tr>' + ''.join(f'<td {th}><b>{e(c)}</b></td>' for c in s['cols']) + '</tr>'
            + ''.join('<tr>' + ''.join(f'<td {td}>{"<b>" if n == 0 else ""}{mail(c)}{"</b>" if n == 0 else ""}</td>' for n, c in enumerate(r)) + '</tr>' for r in s['rows']) + '</table>')
def ep(t, st=''): return f'<p style="{F};font-size:16px;line-height:1.55;color:#22263a;margin:0 0 14px;{st}">{t}</p>'
def eh(t): return f'<h2 style="{F};font-size:20px;line-height:1.25;color:{B["ink"]};margin:28px 0 10px;padding-top:18px;border-top:3px solid {B["acc"]}">{e(t)}</h2>'
def esec(s):
    im = pic(s); s = prep(s)
    out = eh(s['h']) + ''.join(ep(mail(p)) for p in s.get('p', []))
    if im: out += f'<img src="{im[0]}" alt="{e(im[1])}" width="576" style="display:block;border:0;width:100%;max-width:576px;height:auto;border-radius:8px;margin:0 0 14px;{F};font-size:14px;color:#22263a">'
    if s['kind'] in ('bullets', 'outlook'): out += f'<ul style="{F};font-size:16px;line-height:1.5;color:#22263a;margin:0 0 14px;padding-left:20px">' + ''.join(f'<li style="margin-bottom:8px">{mail(b)}</li>' for b in s['items']) + '</ul>'
    if s['kind'] in ('table', 'wins', 'catalysts'): out += etable(s)
    if s['kind'] == 'wins': out += ep(WINS(s), 'font-size:13px;color:#5b6172')
    if s['kind'] == 'videos': out += ''.join(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 16px"><tr><td width="168" style="vertical-align:top;padding-right:14px"><a href="https://www.youtube.com/watch?v={v["id"]}"><img src="https://i.ytimg.com/vi/{v["id"]}/mqdefault.jpg" width="168" alt="{e(v["title"])}" style="display:block;border:0;border-radius:6px;width:168px;height:auto"></a></td><td style="{F};font-size:15px;line-height:1.4;color:#22263a;vertical-align:top"><a href="https://www.youtube.com/watch?v={v["id"]}" style="color:{B["ink"]};font-weight:bold;text-decoration:none">{e(v["title"])}</a><br>{e(v["why"])}</td></tr></table>' for v in s['items'])
    if s['kind'] == 'skool': out += button(B['skool'], s.get('button', B['next'][2])) + chat()
    if s['kind'] == 'prompt': out += f'<div style="font-family:Consolas,Menlo,monospace;font-size:14px;line-height:1.55;color:#22263a;background:{B["soft"]};border-left:4px solid {B["acc"]};padding:14px;margin:0 0 14px;white-space:pre-wrap">{e(s["prompt"])}</div>'
    return out + (ep(mail(s['note']), 'font-size:13px;color:#5b6172') if s.get('note') else '')
def chat(): return ep(f'Prefer to chat? <a href="{DISCORD}" style="color:{B["accd"]};font-weight:bold">Join the free {B["disc"]} Discord</a>.')
def signature():
    pills = ' '.join(f'<a href="{link(n, u)}" style="{F};display:inline-block;background:{B["soft"]};color:{B["accd"]};font-size:14px;font-weight:bold;text-decoration:none;padding:8px 13px;border-radius:18px;margin:0 3px 8px 0">{n}</a>' for n, u in SIGN[2])
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:28px 0 0;border-top:3px solid {B['acc']}"><tr><td width="84" style="padding:20px 16px 14px 0;vertical-align:middle"><img src="{SITE}/newsletter/josh.jpg" width="84" height="84" alt="Josh" style="display:block;border:0;width:84px;height:84px;border-radius:42px"></td><td style="{F};padding:20px 0 14px;vertical-align:middle"><span style="font-size:20px;font-weight:bold;color:{B['ink']}">Josh</span><br><span style="font-size:15px;font-weight:bold;color:{B['accd']}">{e(SIGN[0])}</span><br><span style="font-size:13px;line-height:1.5;color:#5b6172">{e(SIGN[1])}</span></td></tr><tr><td colspan="2" style="padding:0 0 4px">{pills}</td></tr></table>'''
def sign_text(): return ['', 'Josh', SIGN[0], SIGN[1]] + [f'{n}: {link(n, u)}' for n, u in SIGN[2]]
def button(u, t): return f'<p style="margin:0 0 14px"><a href="{u}" style="{F};display:inline-block;background:{B["acc"]};color:{B["onacc"]};font-size:16px;font-weight:bold;text-decoration:none;padding:13px 22px;border-radius:6px">{e(t)}</a></p>'
def frame(pre, top, inner, why):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"></head><body style="margin:0;background:#eef0f5"><div style="display:none;max-height:0;overflow:hidden">{e(pre)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef0f5"><tr><td align="center" style="padding:16px 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:620px;background:#ffffff"><tr><td style="background:{B['ink']};padding:18px 22px;{F}"><span style="color:{B['acc']};font-size:20px;font-weight:bold">{e(B['name'])}</span><br><span style="color:#ffffff;font-size:13px">{top}</span></td></tr><tr><td style="padding:24px 22px">{inner}</td></tr>
<tr><td style="background:#f6f7fb;padding:18px 22px;{F};font-size:12px;line-height:1.6;color:#5b6172">{e(B['risk'])}<br><br>{why}<br><a href="{{{{UNSUB}}}}" style="color:#5b6172">Unsubscribe</a> · <a href="{SITE}/privacy{B['slash']}" style="color:#5b6172">Privacy</a><br>{e(B['brand'])}, by Josh’s Finance LLC · {{{{ADDRESS}}}}</td></tr></table></td></tr></table>{{{{PIXEL}}}}</body></html>'''
def email(i):
    url = f'{SITE}/newsletter/{i["date"]}/'
    inner = f'<h1 style="{F};font-size:26px;line-height:1.2;color:{B["ink"]};margin:0 0 14px">{e(i["title"])}</h1>' + ep('Hi {{FIRST}},') + ''.join(ep(mail(p)) for p in i['intro'])
    if i.get('tiles'): inner += etable({'cols': ['Market' if B['key'] != 'btai' else 'This week', 'Last' if B['key'] != 'btai' else ''], 'rows': i['tiles']})
    inner += ep(e(i['asof']), 'font-size:13px;color:#5b6172') + ''.join(map(esec, i['sections'])) + ('' if MID(i) else eh(B['next'][0]) + ep(e(B['next'][1])) + button(B['skool'], B['next'][2]) + chat()) + ep(f'Prefer to read it in your browser? <a href="{url}" style="color:{B["accd"]}">Open this letter on the site</a>. Questions or a correction? Just reply.', 'font-size:14px') + signature()
    return frame(i['preheader'], f'{label(i)} · {nice(i["date"])}', inner, f'You’re getting this because you signed up with {e(B["brand"])}.')
def now(sun, mid):
    """What the welcome email says about this week, taken from the newest issue so it never needs writing by hand."""
    new = mid if mid and mid['date'] > sun['date'] else sun
    of = lambda x, *k: next((s for s in x['sections'] if s['kind'] in k), None)
    if new is mid: secs = [of(sun, 'table') if B['key'] == 'btai' else of(mid, 'outlook'), of(mid, 'catalysts'), of(mid, 'videos')]
    else: secs = [of(sun, 'table'), next((s for s in sun['sections'] if s['kind'] in ('table', 'bullets') and re.search(r'calendar|dates|watch next', s['h'], re.I)), None)]
    return new, [s for s in secs if s]
HEAD = 'What’s happening in AI' if B['key'] == 'btai' else 'Where the market stands'
def welcome(sun, mid):
    new, secs = now(sun, mid)
    inner = f'<h1 style="{F};font-size:26px;line-height:1.2;color:{B["ink"]};margin:0 0 14px">Here’s your PDF</h1>' + ep('Hi {{FIRST}},') + ep(f'Thanks for signing up. Here’s <b>{e(B["pdf"])}</b>: {e(B["pdfline"])}.') + button(SITE + B['file'], 'Download the PDF')
    inner += ep('You’ll also hear from me twice a week: the full letter on <b>Sunday</b> and a short update on <b>Wednesday</b>. Here’s a first look.')
    inner += eh(HEAD) + ''.join(ep(mail(p)) for p in new['intro'][:1]) + ep(e(new['asof']), 'font-size:13px;color:#5b6172') + ''.join(map(esec, secs))
    inner += ep(f'<a href="{SITE}/newsletter/{new["date"]}/" style="color:{B["accd"]};font-weight:bold">Read the whole letter</a>')
    inner += eh(B['next'][0]) + ep(e(B['next'][1])) + button(B['skool'], B['next'][2]) + chat()
    inner += ep('One quick favor: reply with “got it” or move this to your main inbox, so the next one reaches you.') + signature()
    return frame(f'{B["pdf"]} is inside, plus a look at this week.', 'Welcome', inner, f'You’re getting this because you asked for it at {HOST}/newsletter. Didn’t sign up? Unsubscribe and you won’t hear from us again.')
def welcome_text(sun, mid):
    new, secs = now(sun, mid)
    return '\n'.join(['Hi {{FIRST}},', '', f'Here’s {B["pdf"]}: {SITE}{B["file"]}', '', 'You’ll also hear from me twice a week: the full letter on Sunday and a short update on Wednesday. Here’s a first look.', '', HEAD.upper(), plain(new['intro'][0]), new['asof']] + [x for s in secs for x in tsec(s)] + ['', f'Read the whole letter: {SITE}/newsletter/{new["date"]}/', f'Join the free Skool: {B["skool"]}'] + sign_text() + ['', B['risk'], '', 'Unsubscribe: {{UNSUB}}', f'{B["brand"]}, by Josh’s Finance LLC · {{{{ADDRESS}}}}'])
plain = lambda s: re.sub(r'\[([^\]]+)\]\((https://[^)\s]+)\)', r'\1 (\2)', s).replace('**', '')
def tsec(s):
    s = prep(s)
    return ['', s['h'].upper()] + [plain(p) for p in s.get('p', [])] + [f'- {b["title"]}: https://www.youtube.com/watch?v={b["id"]}' if isinstance(b, dict) else '- ' + plain(b) for b in s.get('items', [])] + (['- ' + ' | '.join(plain(c) for c in r) for r in s['rows']] if s['kind'] in ('table', 'wins', 'catalysts') else []) + ([WINS(s)] if s['kind'] == 'wins' else []) + ([f'Join the free Skool: {B["skool"]}', f'Join the free Discord: {DISCORD}'] if s['kind'] == 'skool' else []) + ([s['prompt']] if s['kind'] == 'prompt' else []) + ([plain(s['note'])] if s.get('note') else [])
def text(i):
    o = [i['title'], ''] + [plain(p) for p in i['intro']] + [i['asof']] + [x for s in i['sections'] for x in tsec(s)]
    return '\n'.join(o + ['', f'Read it online: {SITE}/newsletter/{i["date"]}/'] + sign_text() + ['', B['risk'], '', 'Unsubscribe: {{UNSUB}}', f'{B["brand"]}, by Josh’s Finance LLC · {{{{ADDRESS}}}}'])

if len(sys.argv) > 2 and sys.argv[1] == '--check':
    bad = check(json.load(open(sys.argv[2])), sys.argv[2]); print('OK' if not bad else 'NOT READY:\n- ' + '\n- '.join(bad)); sys.exit(bool(bad))
issues = []
for f in sorted(glob.glob(f'{ROOT}/newsletter/issues/*.json'), reverse=True):
    i = json.load(open(f)); bad = check(i, f)
    if bad: sys.exit(f'{f} NOT READY:\n- ' + '\n- '.join(bad))
    issues.append(i)
for i in issues: save(f'newsletter/{i["date"]}/index.html', issue_page(i))
save('newsletter/index.html', landing(issues))
# Short address for the free Discord. The email's click counter only opens our own sites, and this way the invite can change in one place.
save('discord/index.html', f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={B["invite"]}"><title>Join the free {B["disc"]} Discord</title></head><body style="font:18px/1.6 system-ui,Arial,sans-serif;max-width:520px;margin:12vh auto;padding:0 22px"><h1>Opening Discord</h1><p>If nothing happens, <a href="{B["invite"]}">join the free {B["disc"]} Discord here</a>.</p></body></html>\n')
for n, u in SIGN[2]:
    if u and link(n, u).startswith(f'{SITE}/go/'): save(f'go/{n.lower()}/index.html', f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={u}"><title>{B["brand"]} on {n}</title></head><body style="font:18px/1.6 system-ui,Arial,sans-serif;max-width:520px;margin:12vh auto;padding:0 22px"><h1>Opening {n}</h1><p>If nothing happens, <a href="{u}">open {B["brand"]} on {n} here</a>.</p></body></html>\n')
mid = next((x for x in issues if MID(x)), None)
if mid: save('newsletter/midweek.json', json.dumps({'site': B['key'], 'kind': 'midweek', 'date': mid['date'], 'subject': mid['subject'], 'html': email(mid), 'text': text(mid), 'fromName': B['brand'], 'fromEmail': SENDER}, ensure_ascii=False, indent=1))
i = next(x for x in issues if not MID(x))
save('newsletter/latest.json', json.dumps({'site': B['key'], 'date': i['date'], 'no': i['no'], 'subject': i['subject'], 'html': email(i), 'text': text(i), 'fromName': B['brand'], 'fromEmail': SENDER,
     'welcome': {'subject': f'Your free PDF: {B["pdf"]}', 'html': welcome(i, mid), 'text': welcome_text(i, mid)}}, ensure_ascii=False, indent=1))
sm = f'{ROOT}/sitemap.xml'; t = open(sm).read()
t = re.sub(r'\s*<url>\s*<loc>[^<]*/newsletter/[^<]*</loc>.*?</url>', '', t, flags=re.S)
t = t.replace('</urlset>', ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in [('/newsletter/', i['date'])] + [(f'/newsletter/{x["date"]}/', x['date']) for x in issues]) + '</urlset>')
save('sitemap.xml', t)
print('newsletter built:', HOST, len(issues), 'issue(s), latest', i['date'])
