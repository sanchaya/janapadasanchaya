#!/usr/bin/env python3
"""Lists Internet Archive, Kannada Wikisource and Wikimedia Commons items that may hold Kannada folk songs, for a person
   to check. Writes CSV to the path given. A CSV already there keeps its decision column and any row no longer found.
   python3 scripts/harvest-archive.py data-sources/archive-candidates.csv"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request

SONG = 'ಹಾಡು|ಹಾಡುಗಳು|ಗೀತೆ|ಗೀತೆಗಳು|ಪದಗಳು|ಲಾವಣಿ|ಲಾವಣಿಗಳು|ತ್ರಿಪದಿ|ಸೋಬಾನೆ|ಕೋಲಾಟ|ಗೀಗೀ|songs?|geeth?e|geeth?egalu|haadugalu|padagalu|lavani|sobane|kolata'
FOLK = 'ಜನಪದ|ಜಾನಪದ|janapada|jaanapada|janapad|folk'
# Words that name a kind of folk song by themselves.
FORMS = 'ಲಾವಣಿಗಳು|ಸೋಬಾನೆ|ಕೋಲಾಟ|ಗೀಗೀ|ಬೀಸುವ|ಕುಟ್ಟುವ|ಹಂತಿ|ಡೊಳ್ಳಿನ|ಗರತಿಯ|ತ್ರಿಪದಿಗಳು|sobane|kolata'
# More kinds of song, long ballad epics, spellings in English letters and the names of well-known collections.
MORE = 'ಸೋಬಾನ|ಜೋಗುಳ|ಲಾಲಿ ಹಾಡು|ಬೀಸುಕಲ್ಲಿನ|ಹಂತಿ ಪದ|ರಿವಾಯತ|ಗೊರವರ|ಕಂಸಾಳೆ|ಜುಂಜಪ್ಪ|ಮಂಟೇಸ್ವಾಮಿ|ಮಲೆ ಮಾದೇಶ್ವರ|ಕೃಷ್ಣಗೊಲ್ಲ|ಪಾಡ್ದನ|ಗರತಿಯ ಹಾಡು|ಜಾನಪದ ಖಂಡಕಾವ್ಯ|ಜನಪದ ಕಾವ್ಯ|ಜನಪದ ಮಹಾಕಾವ್ಯ|jogula|sobana|janapada geethe|janapada geetegalu|jaanapada geethegalu|kannada folk song|kannada folk songs|folk songs of karnataka|folk songs of mysore'
phrases = lambda words: '(' + ' OR '.join(f'"{w}"' for w in words.split('|')) + ')'
q = lambda words: '(' + ' OR '.join(words.split('|')) + ')'
QUERIES = [
    f'title:{q(FOLK)} AND title:{q(SONG.replace("?", ""))}',
    f'title:{q(FOLK)} AND language:(kan OR Kannada)',
    f'title:{q(FORMS)}',
    f'subject:{q(FOLK)} AND language:(kan OR Kannada)',
    f'title:{q("ಹಾಡುಗಳು|ಪದಗಳು")} AND language:(kan OR Kannada)',
    f'title:{phrases(MORE)}',
    f'description:{phrases(MORE)}',
    f'description:{q("ಜನಪದ|ಜಾನಪದ")} AND description:{q("ಹಾಡುಗಳು|ಗೀತೆಗಳು")}',
]
FIELDS = ['identifier', 'title', 'creator', 'date', 'mediatype', 'collection', 'licenseurl', 'language']

def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'janapada-sanchaya-harvest/1.0'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=90) as r:
                res = json.load(r)
            if 'error' not in res: return res
            problem = OSError(str(res['error'])[:200])
        except OSError as e:
            problem = e
        if attempt == 3: raise problem
        time.sleep(10 * (attempt + 1))

def wiki(host, query, namespace):
    offset = 0
    while offset is not None:
        args = {'action': 'query', 'list': 'search', 'srsearch': query, 'srnamespace': namespace, 'srlimit': 50, 'sroffset': offset, 'format': 'json'}
        res = fetch(f'https://{host}/w/api.php?' + urllib.parse.urlencode(args))
        yield from res['query']['search']
        offset = res.get('continue', {}).get('sroffset')

def search(query):
    page = 1
    while True:
        args = [('q', query), ('rows', 500), ('page', page), ('output', 'json')] + [('fl[]', f) for f in FIELDS]
        res = fetch('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(args))['response']
        yield from res['docs']
        if page * 500 >= res['numFound']: return
        page += 1

text = lambda v: '; '.join(map(str, v)) if isinstance(v, list) else str(v or '')
KANNADA = re.compile('[\u0c80-\u0cff]')

def kind(d):
    title, coll = text(d.get('title')), text(d.get('collection'))
    if 'legislative' in d['identifier'] or 'goir' in d['identifier'] or 'cbfc' in d['identifier']: return None
    # Other languages that share words such as lavani.
    if not (KANNADA.search(title) or re.search('kan', text(d.get('language')), re.I) or re.search('kannada|karnatak|mysore', title, re.I)): return None
    if d.get('mediatype') in ('audio', 'movies'): return d['mediatype']
    if d['identifier'].startswith(('kuh.', 'shg.')): return 'thesis'
    if d['identifier'].startswith('jst.'): return 'periodical'
    if re.search('ಅಧ್ಯಯನ|ಸಮೀಕ್ಷೆ|study|adhyayana', title, re.I): return 'study'
    if re.search(SONG, title, re.I) or re.search(FORMS, title, re.I): return 'song-book'
    return 'related'

rows = {}
for query in QUERIES:
    for d in search(query):
        k = kind(d)
        if k: rows[d['identifier']] = {**{f: text(d.get(f)) for f in FIELDS}, 'kind': k,
                                       'url': 'https://archive.org/details/' + d['identifier'], 'decision': ''}
# Pages whose title speaks of folk songs, and recordings on Commons.
WIKI = [('kn.wikisource.org', 0, w, 'wikisource') for w in ('intitle:ಜನಪದ', 'intitle:ಜಾನಪದ', 'intitle:ಲಾವಣಿ', 'intitle:ತ್ರಿಪದಿ', 'intitle:ಸೋಬಾನೆ', 'intitle:ಕೋಲಾಟ')]
WIKI += [('commons.wikimedia.org', 6, w, 'commons-audio') for w in ('filetype:audio Kannada folk', 'filetype:audio janapada', 'filetype:audio ಜನಪದ')]
for host, namespace, query, k in WIKI:
    # A busy wiki does not stop the run: what it listed before stays in the file.
    try:
        for d in wiki(host, query, namespace):
            url = f'https://{host}/wiki/' + urllib.parse.quote(d['title'].replace(' ', '_'))
            rows[url] = {'identifier': d['title'], 'title': d['title'], 'kind': k, 'url': url, 'decision': ''}
        time.sleep(2)
    except OSError as e:
        print(f'skipped {host} "{query}": {e}')

# What a person has decided stays, as does a row the searches no longer return.
if os.path.exists(sys.argv[1]):
    with open(sys.argv[1], newline='', encoding='utf-8') as f:
        for old in csv.DictReader(f):
            key = old['url'] if old['kind'] in ('wikisource', 'commons-audio') else old['identifier']
            if key in rows: rows[key]['decision'] = old['decision']
            else: rows[key] = old

order = ['song-book', 'audio', 'movies', 'periodical', 'study', 'thesis', 'related', 'wikisource', 'commons-audio']
with open(sys.argv[1], 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, extrasaction='ignore', fieldnames=['kind', 'identifier', 'title', 'creator', 'date', 'licenseurl', 'collection', 'language', 'mediatype', 'url', 'decision'])
    w.writeheader()
    w.writerows(sorted(rows.values(), key=lambda r: (order.index(r['kind']), r.get('date') or '9999', r['identifier'])))
count = lambda k: sum(r['kind'] == k for r in rows.values())
print(len(rows), {k: count(k) for k in order})
books = [r for r in rows.values() if r['kind'] == 'song-book']
print('song books in ServantsOfKnowledge:', sum('ServantsOfKnowledge' in r.get('collection', '') for r in books),
      '| with a licence stated:', sum(bool(r.get('licenseurl')) for r in books))
