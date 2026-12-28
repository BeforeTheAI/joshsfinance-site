#!/usr/bin/env python3
"""Collect crypto, stock and AI headlines from publisher RSS feeds, rank them and save data/news.json.
Only the headline, link, source and time are kept. Standard library only."""
import datetime as dt, email.utils, html, json, math, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'news.json')
CNBC = 'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id='
# category, source name, feed, domain the links must belong to
FEEDS = [
 ('crypto', 'CoinDesk', 'https://www.coindesk.com/arc/outboundfeeds/rss/', 'coindesk.com'),
 ('crypto', 'Cointelegraph', 'https://cointelegraph.com/rss', 'cointelegraph.com'),
 ('crypto', 'Decrypt', 'https://decrypt.co/feed', 'decrypt.co'),
 ('crypto', 'The Block', 'https://www.theblock.co/rss.xml', 'theblock.co'),
 ('crypto', 'Bitcoin Magazine', 'https://bitcoinmagazine.com/feed', 'bitcoinmagazine.com'),
 ('stocks', 'CNBC', CNBC + '20910258', 'cnbc.com'),
 ('stocks', 'CNBC', CNBC + '10000664', 'cnbc.com'),
 ('stocks', 'CNBC', CNBC + '15839069', 'cnbc.com'),
 ('stocks', 'MarketWatch', 'https://feeds.content.dowjones.io/public/rss/mw_topstories', 'marketwatch.com'),
 ('stocks', 'MarketWatch', 'https://feeds.content.dowjones.io/public/rss/mw_marketpulse', 'marketwatch.com'),
 ('stocks', 'Investing.com', 'https://www.investing.com/rss/news_25.rss', 'investing.com'),
 ('ai', 'TechCrunch', 'https://techcrunch.com/category/artificial-intelligence/feed/', 'techcrunch.com'),
 ('ai', 'The Verge', 'https://www.theverge.com/rss/ai-artificial-intelligence/index.xml', 'theverge.com'),
 ('ai', 'Ars Technica', 'https://arstechnica.com/ai/feed/', 'arstechnica.com'),
 ('ai', 'MIT Technology Review', 'https://www.technologyreview.com/topic/artificial-intelligence/feed', 'technologyreview.com'),
 ('ai', 'CNBC', CNBC + '19854910', 'cnbc.com'),
]
RELEVANT = {
 'crypto': None,
 'stocks': re.compile(r"\b(stocks?|shares?|markets?|nasdaq|s&p|dow|wall street|fed|powell|inflation|cpi|jobs report|rate (cut|hike)s?|treasur\w+|yields?|earnings|revenue|etfs?|ipo|rally|sell-?off|investors?|analysts?|tariffs?|nvidia|tesla|apple|microsoft|amazon|alphabet|google|meta|palantir|spacex|amd|intel|broadcom|oil|gold)\b", re.I),
 'ai': re.compile(r"\b(ai|a\.i\.|openai|anthropic|claude|chatgpt|gpt\S*|gemini|copilot|grok|llms?|nvidia|chips?|chatbots?|agents?|deepmind|mistral|data cent(er|re)s?)\b", re.I),
}
SKIP = re.compile(r"sponsor|press release|partner content|promo code|coupon|\bdeals?\b.*\boff\b|horoscope|price predictions?|\bpresale\b|my (husband|wife|mother|father|sister|brother|son|daughter|boss)|suicid|murder|shooting|sexual|porn|nude|casino|gambl", re.I)
SKIP_URL = re.compile(r"/(opinion|magazine|sponsored|press-releases?|partner|video|videos|podcasts?|sponsored-content|learn|price-analysis)(/|$)", re.I)
HOT = [(re.compile(p, re.I), w) for p, w in [
 (r'\bxrp\b|\bripple\b', 3), (r'\bbitcoin\b|\bbtc\b', 2.5), (r'\bethereum\b|\bether\b|\bsolana\b', 1.5),
 (r'\b(fed|cpi|inflation|rate cut|rate hike|powell)\b', 2.5), (r'\b(sec|cftc|etfs?)\b', 1.5),
 (r'\b(nvidia|tesla|palantir|spacex)\b', 2.5), (r'\b(apple|microsoft|amazon|alphabet|google|meta)\b', 1),
 (r'\b(openai|anthropic|claude|chatgpt|gemini)\b', 2), (r'\b(record|surge|plunge|crash|soar|tumble|hack|exploit)\w*\b', 1.5)]]
STOP = set('a an the and or of to in on for with as at by from is are was be its it this that after before over into amid how why what will has have new says say could may more than not up down out first year years'.split())

def text(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', html.unescape(s or '')))
    return re.sub(r'\s+', ' ', ''.join(c for c in s if c.isprintable() or c.isspace())).strip()

def when(s):
    s = (s or '').strip()
    try: d = email.utils.parsedate_to_datetime(s)
    except Exception:
        try: d = dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        except Exception: return None
    return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).astimezone(dt.timezone.utc)

def parse(raw, cat, source, domain, now):
    if b'<!ENTITY' in raw[:5000]: raise ValueError('entity declarations refused')
    out = []
    for it in ET.fromstring(raw).iter():
        if it.tag.split('}')[-1] not in ('item', 'entry'): continue
        f = {}
        for c in it:
            k = c.tag.split('}')[-1]
            if k == 'link' and c.get('href'):
                if c.get('rel', 'alternate') == 'alternate': f['link'] = c.get('href')
            else: f.setdefault(k, c.text or '')
        title, link = text(f.get('title')), (f.get('link') or '').strip()
        d = when(f.get('pubDate') or f.get('published') or f.get('updated') or f.get('date'))
        p = urllib.parse.urlsplit(link)
        host = (p.hostname or '').lower()
        if not d or d > now + dt.timedelta(minutes=30) or p.scheme != 'https': continue
        if host != domain and not host.endswith('.' + domain): continue
        if not 20 <= len(title) <= 180 or SKIP.search(title) or SKIP_URL.search(p.path): continue
        if RELEVANT[cat] and not RELEVANT[cat].search(title): continue
        out.append({'title': title, 'url': urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, '', '')),
                    'source': source, 'date': d.strftime('%Y-%m-%dT%H:%M:%SZ'), 'cat': cat})
    return out

def words(t): return {w for w in re.findall(r"[a-z0-9$%.]+", t.lower().replace("'s", '')) if len(w) > 2 and w not in STOP}

def rank(items, now):
    groups = []
    for it in sorted(items, key=lambda i: i['date'], reverse=True):
        w = words(it['title'])
        for g in groups:
            same = len(w & g['w'])
            if same >= 3 and same / max(1, min(len(w), len(g['w']))) >= .5:
                if it['source'] != g['source'] and it['source'] not in g['also']: g['also'].append(it['source'])
                break
        else: groups.append(dict(it, w=w, also=[]))
    for g in groups:
        age = (now - when(g['date'])).total_seconds() / 3600
        g['score'] = round(6 * len(g['also']) + min(6, sum(w for r, w in HOT if r.search(g['title']))) + 7 * math.exp(-max(0, age) / 14), 2)
        del g['w']
    return sorted(groups, key=lambda g: -g['score'])

def main():
    now = dt.datetime.now(dt.timezone.utc)
    try: old = json.load(open(OUT))
    except Exception: old = {'items': []}
    got, status = [], []
    for cat, source, url, domain in FEEDS:
        try:
            r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; JoshsFinanceNews/1.0; +https://joshsfinance.com/news/)', 'Accept': 'application/rss+xml, application/xml, text/xml, */*'})
            x = parse(urllib.request.urlopen(r, timeout=20).read(4_000_000), cat, source, domain, now)
            got += x; status.append(f'ok   {source:22} {len(x):3} {cat}')
        except Exception as e: status.append(f'FAIL {source:22} {type(e).__name__}: {str(e)[:80]}')
    print('\n'.join(status))
    keep = []
    for cat in ('crypto', 'stocks', 'ai'):
        pool = {i['url']: i for i in got if i['cat'] == cat}
        for i in old['items']:   # a feed that is down for an hour should not empty its section
            if i['cat'] == cat: pool.setdefault(i['url'], {k: i[k] for k in ('title', 'url', 'source', 'date', 'cat')})
        for hours in (36, 72, 120):
            fresh = [i for i in pool.values() if now - when(i['date']) < dt.timedelta(hours=hours)]
            if len(fresh) >= 10: break
        keep += rank(fresh, now)[:14]
    keep.sort(key=lambda g: -g['score'])
    if not keep: print('No headlines collected, keeping the old file.'); return 0
    if [i['url'] for i in keep] == [i['url'] for i in old['items']]: print('Nothing new.'); return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'updated': now.strftime('%Y-%m-%dT%H:%M:%SZ'), 'items': keep}, open(OUT, 'w'), indent=1, ensure_ascii=False)
    print(len(keep), 'headlines saved'); return 0

if __name__ == '__main__': sys.exit(main())
