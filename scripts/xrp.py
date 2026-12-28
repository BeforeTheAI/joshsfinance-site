#!/usr/bin/env python3
"""Refresh data/xrp.json for /xrp-news/: finished daily XRP candles from Coinbase and XRP headlines.
Only complete UTC days are kept, so this changes at most once a day plus whenever a new headline appears."""
import datetime as dt, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import news

OUT = os.path.join(news.ROOT, 'data', 'xrp.json')
XRP = re.compile(r"\bxrp\b|\bripple('s)?\b|\bxrpl\b|\brlusd\b", re.I)

def get(url):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; JoshsFinanceNews/1.0; +https://joshsfinance.com/news/)'})
    return urllib.request.urlopen(r, timeout=20).read(4_000_000)

def main():
    now = dt.datetime.now(dt.timezone.utc)
    try: old = json.load(open(OUT))
    except Exception: old = {'days': [], 'items': []}
    days = old['days']
    try:
        today = now.strftime('%Y-%m-%d')
        got = [{'d': dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%d'), 'l': lo, 'h': hi, 'c': c}
               for t, lo, hi, o, c, v in json.loads(get('https://api.exchange.coinbase.com/products/XRP-USD/candles?granularity=86400'))]
        got = sorted([g for g in got if g['d'] < today and 0 < g['l'] <= g['c'] <= g['h']], key=lambda g: g['d'], reverse=True)[:30]
        if len(got) == 30: days = got
        else: print('Unexpected candle data, keeping the old prices.')
    except Exception as e: print('Prices failed:', type(e).__name__, str(e)[:80])
    pool = {i['url']: i for i in old['items']}
    for cat, source, url, domain in news.FEEDS:
        if cat != 'crypto': continue
        try:
            for i in news.parse(get(url), cat, source, domain, now):
                if XRP.search(i['title']): pool[i['url']] = i
        except Exception as e: print('FAIL', source, type(e).__name__, str(e)[:80])
    items = sorted((i for i in pool.values() if now - news.when(i['date']) < dt.timedelta(days=21)), key=lambda i: i['date'], reverse=True)[:12]
    new = {'days': days, 'items': items}
    if new == old: print('XRP: nothing new.'); return
    json.dump(new, open(OUT, 'w'), indent=1, ensure_ascii=False)
    print('XRP:', len(days), 'days,', len(items), 'headlines')

if __name__ == '__main__': main()
