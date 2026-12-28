#!/usr/bin/env python3
"""Takes the folk songs out of the Kannada Wikisource pages marked "import" in the candidate list (rows of kind wikisource),
   and writes one file per page to data-sources/songs/, unreviewed, as scripts/import-archive.py does for books.
   Wikisource's text is CC BY-SA 4.0: the site shows the page link and that licence with each song.
     python3 -I scripts/import-wikisource.py data-sources/archive-candidates.csv data-sources/songs
     python3 -I scripts/import-wikisource.py --survey out.json   lists pages that may hold folk songs, with their poems
   A song is a <poem> block, cut at the song numbers (೧. or ||೧||) when it has them. "import whole" keeps each block whole,
   for a ballad. The decision's last words name the kind, as in "import ಜೋಗುಳ". Prose paragraphs inside a poem are left out."""
import csv, html.parser, importlib.util, json, os, re, sys, time, urllib.parse, urllib.request

spec = importlib.util.spec_from_file_location('archive', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import-archive.py'))
archive = importlib.util.module_from_spec(spec); spec.loader.exec_module(archive)
UNSORTED, KINDS, KN, PROSE, NUMBERING, VERSE_NO = archive.UNSORTED, archive.KINDS, archive.KN, archive.PROSE, archive.NUMBERING, archive.VERSE_NO

HOST = 'kn.wikisource.org'
AGENT = 'janapada-sanchaya-import/1.0 (https://janapada.sanchaya.net)'  # Wikimedia asks for a plain agent that names the site
WORDS = ['ಜನಪದ ಗೀತೆ', 'ಜಾನಪದ ಗೀತೆ', 'ಜನಪದ ಹಾಡು', 'ಜಾನಪದ ಹಾಡು', 'ಜನಪದ ಗೀತೆಗಳು', 'ಲಾವಣಿ', 'ಸೋಬಾನೆ', 'ತ್ರಿಪದಿ', 'ಕೋಲಾಟ',
         'ಜೋಗುಳ', 'ಬೀಸುವ ಪದ', 'ಕುಟ್ಟುವ ಪದ', 'ಗೀಗೀ', 'ಹಂತಿ ಪದ', 'ಜನಪದ ಕಾವ್ಯ', 'ಜನಪದ ಸಾಹಿತ್ಯ', 'ಜಾನಪದ']

def api(**args):
    url = f'https://{HOST}/w/api.php?' + urllib.parse.urlencode({**args, 'format': 'json', 'formatversion': 2, 'maxlag': 5})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': AGENT}), timeout=60) as r:
                res = json.load(r)
            if 'error' not in res:
                time.sleep(1)  # one request a second, well inside Wikimedia's limits
                return res
            problem = OSError(str(res['error'])[:200])
        except OSError as e:
            problem = e
        if attempt == 3: raise problem
        time.sleep(10 * (attempt + 1))

class Poems(html.parser.HTMLParser):
    """The text of each <div class="poem"> on a rendered page, with its line breaks. A page that sets its song as plain
       paragraphs, with <br> at each line, has no poem block: its paragraphs are kept in .text for that."""
    def __init__(self):
        super().__init__(); self.poems, self.depth, self.buf, self.par, self.text = [], 0, [], 0, []
    def handle_starttag(self, tag, attrs):
        if self.depth:
            if tag == 'div': self.depth += 1
            if tag == 'br': self.buf.append('\n')
        elif tag == 'div' and 'poem' in (dict(attrs).get('class') or '').split():
            self.depth, self.buf = 1, []
        elif tag == 'p': self.par = 1
        elif tag == 'br' and self.par: self.text.append('\n')
    def handle_endtag(self, tag):
        if not self.depth:
            if tag == 'p' and self.par: self.par = 0; self.text.append('\n\n')
            return
        if tag == 'p': self.buf.append('\n\n')
        if tag == 'div':
            self.depth -= 1
            if not self.depth: self.poems.append(''.join(self.buf))
    def handle_data(self, data):
        if self.depth: self.buf.append(data.replace('\n', ''))  # the page's own newlines sit beside each <br>
        elif self.par: self.text.append(data.replace('\n', ''))

def page(title):
    res = api(action='parse', page=title, prop='text|templates|categories', redirects=1)['parse']
    p = Poems(); p.feed(res['text'])
    clean = lambda t: '\n'.join(l.strip() for l in t.replace('\xa0', ' ').split('\n')).strip()
    return {'title': res['title'], 'url': f'https://{HOST}/wiki/' + urllib.parse.quote(res['title'].replace(' ', '_')),
            'templates': [t['title'] for t in res['templates']], 'categories': [c['category'] for c in res['categories']],
            'pageid': res['pageid'], 'poems': [c for c in map(clean, p.poems or [''.join(p.text)]) if c]}

def survey(out):
    found = {}
    for w in WORDS:
        for query in (w, f'intitle:"{w}"'):
            for d in api(action='query', list='search', srsearch=query, srnamespace=0, srlimit=100)['query']['search']:
                found.setdefault(d['title'], d['wordcount'])
    rows = []
    for title in sorted(found):
        try: p = page(title)
        except OSError as e: print('skipped', title, e); continue
        lic = [t for t in p['templates'] if re.search(r'PD|CC|[Ll]icen|ಪರವಾನ|ಸಾರ್ವಜನಿಕ|copyright', t)]
        rows.append({**{k: p[k] for k in ('title', 'url', 'categories')}, 'licence': lic, 'poems': len(p['poems']),
                     'lines': sum(x.count('\n') + 1 for x in p['poems']), 'sample': p['poems'][:3]})
    rows.sort(key=lambda r: -r['lines'])
    with open(out, 'w', encoding='utf-8') as f: json.dump(rows, f, ensure_ascii=False, indent=1)
    print(len(found), 'pages,', sum(r['poems'] > 0 for r in rows), 'with poems,', sum(r['poems'] for r in rows), 'poems')

def prose(par):
    lines = par.split('\n')
    return sum(map(len, lines)) / len(lines) > 70 or sum(bool(PROSE.search(w)) for w in par.split()) >= 2

def pieces(poem, whole):
    """The songs in one poem block: its prose paragraphs, headings and edit links left out."""
    # A long line inside a poem is a prose paragraph that the page forgot to close the poem before.
    lines = [l for l in re.sub(r'(?m)^<\w+>$', '', poem).split('\n') if not re.search(r'ಸಂಪಾದಿಸು\]|</|^ಸೂಚನೆ:', l) and not (len(l) > 90 and prose(l))]
    # A song that ends a sentence with "." and then runs into one more bare line has the next paragraph's first line in it.
    if len(lines) > 2 and lines[-2].endswith('.') and not re.search(r'[.,!?|।॥„]$', lines[-1]): lines = lines[:-1]
    pars = [p for p in re.split(r'\n\s*\n', '\n'.join(lines)) if p.strip() and not prose(p)]
    if whole: return ['\n\n'.join(pars)]
    lines = '\n'.join(pars).split('\n')
    out = [[]]
    if any(NUMBERING.match(l) for l in lines):
        for l in lines:
            if NUMBERING.match(l) and out[-1]: out.append([])
            out[-1].append(NUMBERING.sub('', l))
    elif any(VERSE_NO.search(l) for l in lines):
        for l in lines:
            out[-1].append(VERSE_NO.sub('', l))
            if VERSE_NO.search(l): out.append([])
    else:
        return [p for p in pars if len(KN.findall(p)) >= 12]
    songs = ['\n'.join(l.strip(' |') for l in s if l.strip()) for s in out]
    return [s for s in songs if s.count('\n') >= 1 and len(KN.findall(s)) >= 12]

def write(row, folder):
    p = page(row['identifier'])
    decision, lang = archive.language(row['decision'])
    decision = decision.split()[1:]
    whole = decision[:1] == ['whole']
    kind = ' '.join(decision[1:] if whole else decision) or UNSORTED
    if kind != UNSORTED and kind not in KINDS: return f'{p["title"]}: "{kind}" is not a kind in data-sources/kinds.json'
    # A page set as plain paragraphs may open with its own title, as in "title - ಜನಪದ ಗೀತೆ".
    found = [s for poem in p['poems'] for s in pieces(poem.split('\n', 1)[-1] if poem.startswith(p['title']) else poem, whole)]
    if not found: return f'{p["title"]}: no songs in {len(p["poems"])} poems'
    volume = f'“{p["title"]}”'  # quoted, so it never matches a printed book's volume
    # The University of Mysore gave its encyclopaedia under CC BY-SA 3.0; the rest of Wikisource is CC BY-SA 4.0.
    licence = '3.0' if p['title'].startswith('ಮೈಸೂರು ವಿಶ್ವವಿದ್ಯಾನಿಲಯ ವಿಶ್ವಕೋಶ/') else '4.0'
    data = {'books': [{'book_name': 'ಕನ್ನಡ ವಿಕಿಸೋರ್ಸ್', 'book_volume': volume, 'author': 'ಕನ್ನಡ ವಿಕಿಸೋರ್ಸ್', 'publisher': f'ಕನ್ನಡ ವಿಕಿಸೋರ್ಸ್, CC BY-SA {licence}', 'published_year': ''}],
            'people': [{'name': kind, 'book': volume, 'information': 'ಯಾವ ಬಗೆಯ ಹಾಡು ಎಂದು ಇನ್ನೂ ಗುರುತಿಸಿಲ್ಲ.' if kind == UNSORTED else ''}],
            'vachanas': [{'book': volume, 'poet': kind, 'number': n, 'url': p['url'], 'text': t, **({'language': lang} if lang else {})} for n, t in enumerate(found, 1)]}
    with open(os.path.join(folder, f'kn.wikisource.{p["pageid"]}.json'), 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=1)
    return f'{p["title"]}: {len(found)} songs from {len(p["poems"])} poems'

def main(rows, folder):
    done = {json.load(open(os.path.join(folder, f), encoding='utf-8'))['vachanas'][0]['url'] for f in os.listdir(folder) if f.startswith('kn.wikisource.')}
    for r in rows:
        if r['kind'] != 'wikisource' or not r['decision'].strip().startswith('import') or r['url'] in done: continue
        try: print(write(r, folder), flush=True)
        except OSError as e: print(f'{r["identifier"]}: skipped this time, {e}')  # the next run tries again

def check():
    p = Poems(); p.feed('<p>x</p><div class="poem"><p>ಒಂದು<br>ಎರಡು<div>ಮೂರು</div></p></div><div>no</div>')
    assert p.poems == ['ಒಂದು\nಎರಡುಮೂರು\n\n'], p.poems
    tripadi = 'ಅಚ್ಚ ಕೆಂಪಿನ ಬಳೆ ಪಚ್ಚೆ ಹಸುರಿನ ಬಳೆ\nಎನ್ನ ಹಡೆದವ್ವಗೆ ಬಲು ಆಸೆ\nಬಳೆಗಾರ ಹೋಗಿ ಬಾ ನನ್ನ ತವರೀಗೆ'
    assert pieces(f'೧.{tripadi}\n\n೨.{tripadi}', False) == [tripadi, tripadi]
    note = 'ಶ್ರೀಮಂತಿಕೆ ಬಂದಾಗ ಬಂಗಾರದ ಬಳೆಯನ್ನು ಕೈಗೆ ತೊಟ್ಟು ಬಡತನದಲ್ಲಿರುವವರ ಅಸಹಾಯಕತೆಯನ್ನು ನಿಂದಿಸಬಾರದು. ಅದು ಬಂದಷ್ಟೇ ವೇಗವಾಗಿ ದೂರಾಗಬಹುದು.'
    assert pieces(f'{tripadi} ||1||\n\n{note}\n\n{tripadi} ||2||', False) == [tripadi, tripadi]
    assert pieces(f'{tripadi}\n\n{tripadi}', True) == [f'{tripadi}\n\n{tripadi}']
    assert archive.language('import whole ಸುಗ್ಗಿ ಹಾಡು ಭಾಷೆ:ಕೊಡವ') == ('import whole ಸುಗ್ಗಿ ಹಾಡು', 'ಕೊಡವ')
    assert pieces(f'ಮೂಲ ಗೀತೆ[ಮೂಲವನ್ನು ಸಂಪಾದಿಸು]\n{tripadi}', False) == [tripadi]
    p = Poems(); p.feed('<div class="mw-parser-output"><p>ಒಂದು<br>\nಎರಡು<br></p><ol><li>ಪಟ್ಟಿ</li></ol><p>ಮೂರು</p></div>')
    assert (p.poems, ''.join(p.text)) == ([], 'ಒಂದು\nಎರಡು\n\n\nಮೂರು\n\n'), (p.poems, p.text)
    essay = 'ಇದು ಕುಂತಿಪೂಜೆಯ ನಾಂದಿಹಾಡು. ಕೊಂತಿಪದಗಳಲ್ಲಿ ಕೊಂತಿಯನ್ನು ಪ್ರಧಾನವಾಗಿಟ್ಟುಕೊಂಡು ಪಾಂಡವರಿಗೆ ಸಂಬಂಧಿಸಿದಂತೆ ಹುಟ್ಟಿರುವ ಗೀತೆಗಳೇ ಹೆಚ್ಚಾಗಿವೆ. ಕೊಂತಿಪದಗಳು ಸಹೃದಯರ ಮನಸ್ಸನ್ನು ಸೂರೆಗೊಳ್ಳುತ್ತವೆ.'
    assert pieces(f'{tripadi}\n{essay}\n<poem>\n{tripadi}', False) == [tripadi, tripadi]
    assert pieces('ಬಾಳೆಯ ತೋಟದಲಿ ಬಾಲನಾಡುತ ಬಂದ\nಶ್ರೀ ದ್ರೌಪದೀ ದೇವಿ ಬೆಳಗದಳಾರತಿಯ.\nಮನೆಯಲ್ಲಿ ಪ್ರಾರಂಭವಾಗುವ ಕೊಂತಿಪೂಜೆ ಬಾಳಿಗೆ', True) == ['ಬಾಳೆಯ ತೋಟದಲಿ ಬಾಲನಾಡುತ ಬಂದ\nಶ್ರೀ ದ್ರೌಪದೀ ದೇವಿ ಬೆಳಗದಳಾರತಿಯ.']

if __name__ == '__main__':
    check()
    if sys.argv[1:2] == ['--survey']: survey(sys.argv[2])
    elif len(sys.argv) == 3: main(list(csv.DictReader(open(sys.argv[1], newline='', encoding='utf-8'))), sys.argv[2])
    elif sys.argv[1:2] != ['--check']: sys.exit(__doc__)
