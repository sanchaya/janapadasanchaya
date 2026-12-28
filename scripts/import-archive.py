#!/usr/bin/env python3
"""Takes songs out of the Internet Archive's OCR of the books marked "import" in the candidate list, and writes one file
   per book to data-sources/songs/, in the form that scripts/add-vachanas.js loads. The songs go in unreviewed.
     python3 -I scripts/import-archive.py data-sources/archive-candidates.csv data-sources/songs
     python3 -I scripts/import-archive.py --survey data-sources/archive-candidates.csv data-sources/ocr-survey.csv
   With --ocr N before the paths, up to N marked books that the Archive has no OCR for are read with Tesseract
   (it needs tesseract-ocr, tesseract-ocr-kan and poppler-utils), as the old Digital Library of India scans need.
   A file already in data-sources/songs/ is never written again, so hand corrections in it stay.
   The decision "import" files a book's songs under ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು; "import ಸೋಬಾನೆ" files them under ಸೋಬಾನೆ.
   A word "ಭಾಷೆ:ಕೊಡವ" in the decision records the language or dialect the book names for its songs.
   "import whole ಲಾವಣಿ" keeps each ballad whole, for books that print its name at the top of its pages.
   Only short-lined blocks that the OCR read with confidence are kept: prose, notes and garbled text are left out."""
import concurrent.futures, csv, glob, gzip, html.parser, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.parse, urllib.request

UNSORTED = 'ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು'  # not in kinds.json: songs wait here until someone gives them a kind
try:
    KINDS = {k['name'][0] for g in json.load(open('data-sources/kinds.json', encoding='utf-8'))['groups'] for k in g['kinds']}
except FileNotFoundError: KINDS = set()
KN = re.compile('[\u0c80-\u0cff]')
SIGN = '\u0c81-\u0c83\u0cbc\u0cbe-\u0cd6\u0ce2\u0ce3'  # signs that must follow a letter
BAD = re.compile(f'(^|[^\u0c80-\u0cff\u200c\u200d])[{SIGN}]|[\u0cbe-\u0ccc\u0ce2\u0ce3][\u0cbe-\u0ccc\u0ce2\u0ce3]')
JUNK = re.compile(r'^[\s\d೦-೯.,:;|।॥()\[\]\-–—*"\'‘’“”!?]*$')
NUMBERING = re.compile(r'^\s*[0-9೦-೯]+\s*[.)]\s*')  # a song's number in the book
VERSE_NO = re.compile(r'\s*[|।॥]*\s*[0-9೦-೯]+\s*([|।॥]+|$)\s*$', re.M)  # a stanza's or line's number at a line's end
MARK = re.compile(r'\s*[*†]+')  # footnote marks
# Words of title pages, prefaces and publisher notes, which never come in a folk song.
FRONT = re.compile(r'ಪ್ರಕಟನೆ|ಪ್ರಕಟಣೆ|ಗ್ರಂಥಮಾಲೆ|ಬೆಲೆ ?ರೂ|ರೂ\.|ಮುದ್ರಣ|ಮುದ್ರಕ|ವಿಶ್ವ ?ವಿದ್ಯಾ|ಸಂಪಾದಕ|ಪ್ರಕಾಶಕ|ಉಪನ್ಯಾಸ|ಸಂಸ್ಥೆ|ಅಧ್ಯಯನ|ಪರಿವಿಡಿ|ಮುನ್ನುಡಿ|ಪ್ರಸ್ತಾವನೆ|ನಿರ್ದೇಶನಾಲಯ|ನಿರ್ದೇಶಕ|ಸರ್ಕಾರ|ಸರಕಾರ|ಅಕಾಡೆಮಿ|ವಿನ್ಯಾಸ|ಪುಸ್ತಕ|ಕುಲಪತಿ|ಅಧ್ಯಕ್ಷರು|ಕಾರ್ಯದರ್ಶಿ')
# Endings of written prose verbs; a sung line says ಬಂದಾನ or ಬರುತಾನೆ, an essay ಬರುತ್ತದೆ.
PROSE = re.compile(r'(ತ್ತದೆ|ತ್ತವೆ|ತ್ತಾರೆ|ತ್ತೇವೆ|ತ್ತಿದೆ|ತ್ತಿವೆ|ವುದು|ವುದನ್ನು|ವುದಕ್ಕೆ|ಲಾಗಿದೆ|ಬಹುದು|ಗಿವೆ|ಸಿವೆ|ದ್ದಾರೆ|ದ್ದಾನೆ|ದ್ದಾಳೆ)[.,]?$')
INNER = re.compile(r'(?<!\.)[,.;](?!\.)(?=\s*\S)')  # a comma or stop inside a line, not an ellipsis
GLOSS = re.compile(r'^\S+(\s\S+)?\s*[-–—]\s*\S', re.M)
end = lambda m: ' ॥' if m[1] else ''
MIN_CONF, MAX_AVG_LINE, LINES = 75, 42, (2, 24)
OCR_LEFT = 0

def fetch(url, tries=4):
    request = urllib.request.Request(url, headers={'User-Agent': 'janapada-sanchaya-import/1.0'})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=120) as r:
                data = r.read()
            return gzip.decompress(data) if data[:2] == b'\x1f\x8b' else data
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            problem = e
        except OSError as e:
            problem = e
        if attempt == tries - 1: raise problem
        time.sleep(10 * (attempt + 1))

class Hocr(html.parser.HTMLParser):
    """pages: for each ocr_page, its paragraphs; a paragraph is a list of lines, a line a list of (word, confidence)."""
    def __init__(self):
        super().__init__(); self.pages, self.stack, self.word = [], [], None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = a.get('class', '')
        self.stack.append(cls)
        if cls == 'ocr_page': self.pages.append([])
        elif cls == 'ocr_par' and self.pages: self.pages[-1].append([])
        elif cls == 'ocr_line' and self.pages and self.pages[-1]: self.pages[-1][-1].append([])
        elif cls == 'ocrx_word':
            m = re.search(r'x_wconf (\d+)', a.get('title', ''))
            self.word = ['', int(m[1]) if m else 0]
    def handle_endtag(self, tag):
        cls = self.stack.pop() if self.stack else ''
        if cls == 'ocrx_word' and self.word is not None:
            if self.pages and self.pages[-1] and self.pages[-1][-1] and self.word[0].strip():
                self.pages[-1][-1][-1].append((self.word[0].strip(), self.word[1]))
            self.word = None
    def handle_data(self, data):
        if self.word is not None: self.word[0] += data

def songs(pages):
    """(page index, text) for each block that reads like a song. Also returns how many blocks were looked at."""
    kept, seen = [], 0
    for i, paragraphs in enumerate(pages):
        for par in paragraphs:
            lines = [l for l in par if l and not JUNK.match(t := ' '.join(w for w, _ in l)) and KN.search(t)]
            if not lines: continue
            seen += 1
            words = [w for l in lines for w in l]
            text = '\n'.join(' '.join(w for w, _ in l) for l in lines)
            letters = re.sub(r'[\s\d೦-೯.,:;|।॥()\[\]\-–—*"\'‘’“”!?]', '', text)
            if not (LINES[0] <= len(lines) <= LINES[1]) or len(words) < 4 or not letters: continue
            if sum(map(len, KN.findall(text))) / len(letters) < 0.97: continue
            if sum(c for _, c in words) / len(words) < MIN_CONF: continue
            if len(BAD.findall(text)) > len(letters) / 200: continue
            if sum(len(l) for l in text.split('\n')) / len(lines) > MAX_AVG_LINE: continue  # prose, not verse
            # Sentences, notes, references and glosses: lines that end in a full stop, figures, brackets.
            if sum(l.rstrip(' "”’').endswith('.') for l in text.split('\n')) > len(lines) / 3 or re.search(r'[0-9()\[\]:]', NUMBERING.sub('', text)): continue
            if len(re.findall(r'[೦-೯]+\s*\.', text)) > 1: continue  # a list of contents
            text = MARK.sub('', VERSE_NO.sub(end, NUMBERING.sub('', text)))
            if GLOSS.search(text) or re.search(r'[೦-೯]{3}', text): continue  # a word list with meanings, an address or a year
            if re.search(r'ಡಾ\.|ಶ್ರೀಮತಿ|ಪ್ರೊ\.', text): continue  # names of the editors and the committee
            if len(re.findall(r'[೦-೯]+', text)) > 2: continue  # an index of words or pages
            if FRONT.search(text) or sum(len(INNER.findall(l)) for l in text.split('\n')) >= max(2, len(lines) / 2): continue  # front matter; prose cut into lines
            n = sum(bool(PROSE.search(w)) for w in text.split())
            if n >= 2 or n and any(l.rstrip(' "”’').endswith('.') for l in text.split('\n')) or len(letters) < 12: continue  # an essay quoting a song, or a scrap
            kept.append((i, text))
    return kept, seen

WORDS = re.compile(r'(ತ್ತದೆ|ತ್ತವೆ|ತ್ತಾರೆ|ತ್ತಾನೆ|ತ್ತಾಳೆ|ತ್ತೇವೆ|ತ್ತಿದೆ|ತ್ತಿವೆ|ವುದು|ವುದನ್ನು|ವುದಕ್ಕೆ|ವುದೇ|ಲಾಗಿದೆ|ಬಹುದು|ಗಿವೆ|ಸಿವೆ|ದ್ದಾರೆ|ದ್ದಾನೆ|ದ್ದಾಳೆ|ಗಿದೆ|ಗಳನ್ನು|ಅಲ್ಲದೆ|ಹಾಗೂ|ಎಂದರೆ|ಆದರೆ|ಮತ್ತು)[.,!?]?$')
STANZA = re.compile(r'[|।॥]')

def unprose(text, title=''):
    """A study book's block with the scholar's sentences and the running heads taken out, keeping the song lines.
       None when nothing of a song is left. Only for study books: in a song book these rules cut real lines."""
    def prose(l):
        if STANZA.search(l): return False
        n = sum(bool(WORDS.search(w)) for w in l.split())
        return len(l) >= 52 or len(l) >= 40 and n > 0 or n >= 2
    head = re.compile(rf'^([೦-೯0-9]+\s+)?{re.escape(title)}(\s+[೦-೯0-9]+)?$') if title else None
    lines, out, prev, ended = text.split('\n'), [], False, True
    for l in lines:
        # A short line straight after a prose line, with no sentence end between them, is that sentence's tail.
        p = prose(l) or prev and not STANZA.search(l) and len(l) < 40 and not ended
        if not (p or head and head.match(l.strip())): out.append(l)
        prev, ended = p, l.rstrip(' "”’').endswith(('.', '!', '?'))
    if len(out) < len(lines):  # a scholar's paragraph was here: its shorter lines go too
        out = [l for l in out if STANZA.search(l) or not (len(l) >= 40 or any(WORDS.search(w) for w in l.split()) or l.rstrip(' "”’').endswith(('.', '?')) and len(l) >= 20)]
    t = '\n'.join(out).strip()
    if len(out) < 2 or len(KN.findall(t)) < 12 or all(re.match(r'[೦-೯0-9]+\.?\s', l) for l in out): return None  # a scrap, or a list of contents
    return t

def verse(lines):
    """The cleaned text of a paragraph if it reads as lines of a ballad, else None. Laxer than songs(): a ballad's stanza may be one line."""
    text = '\n'.join(' '.join(w for w, _ in l) for l in lines)
    words = [w for l in lines for w in l]
    letters = re.sub(r'[\s\d೦-೯.,:;|।॥()\[\]\-–—*"\'‘’“”!?]', '', text)
    if len(words) < 2 or not letters or sum(map(len, KN.findall(text))) / len(letters) < 0.95: return None
    if sum(c for _, c in words) / len(words) < MIN_CONF - 10 or len(BAD.findall(text)) > len(letters) / 100: return None
    if sum(len(l) for l in text.split('\n')) / len(lines) > MAX_AVG_LINE: return None
    if sum(l.rstrip(' "”’').endswith('.') for l in text.split('\n')) > len(lines) / 3: return None
    text = MARK.sub('', VERSE_NO.sub(end, NUMBERING.sub('', text)))
    if re.search(r'[0-9()\[\]:]', text) or GLOSS.search(text) or re.search(r'ಡಾ\.|ಶ್ರೀಮತಿ|ಪ್ರೊ\.', text): return None
    return text

def ballads(pages, title):
    """(page index, text) for each whole ballad, in a book that prints the ballad's name at the top of its pages and the
       book's name at the top of the others, as the Mysore University lavani books do. A ballad runs from the first page
       with its name to the page before the next name; its stanzas are kept apart by an empty line.
       shortcut: a ballad whose name heads only one page joins the one before it; mark such books plain "import" instead."""
    import difflib
    key = lambda t: re.sub(r'[^\u0c80-\u0cff ]', '', re.sub(r'[\s.|]+[0-9೦-೯]+[\s.|]*$', '', t)).strip() + (m[1] if (m := re.search(r'[-–]\s*([೦-೯0-9])\s*$', t)) else '')
    like = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio() >= 0.6
    heads = []  # per page: the key of its top line, if that line can be a name
    for paragraphs in pages:
        top = [' '.join(w for w, _ in par[0]) for par in paragraphs[:3] if len(par) == 1 and par[0]]
        top = [k for t in top if (k := key(t)) and len(k.split()) <= 4 and not JUNK.match(t)]
        heads.append(next((k for k in top if not like(k, key(title)) and not like(k, key(title).split()[0])), None))
    names = []  # [key, pages it heads]
    for k in filter(None, heads):
        if (n := next((n for n in names if like(n[0], k)), None)): n[1] += 1
        else: names.append([k, 1])
    names = [n[0] for n in names if n[1] > 1]
    found, now, start, body, seen = [], None, 0, [], [0]
    def close():  # a front matter, preface or glossary page set is mostly prose, so few of its lines are kept
        kept = sum(t.count('\n') + 1 for t in body)
        if now and kept >= 40 and kept >= 0.6 * seen[0]: found.append((start, '\n\n'.join(body)))
    for i, paragraphs in enumerate(pages):
        name = next((n for n in names if heads[i] and like(n, heads[i])), None)
        if name and name != now:
            close()
            now, start, body, seen[0] = name, i, [], 0
        if not now: continue  # the pages before the first ballad
        for par in paragraphs:
            lines = [l for l in par if l and not JUNK.match(t := ' '.join(w for w, _ in l)) and KN.search(t)]
            if not lines or len(lines) == 1 and (k := key(' '.join(w for w, _ in lines[0]))) and (like(k, now) or like(k, key(title))): continue
            seen[0] += len(lines)
            if (text := verse(lines)): body.append(text)
    close()
    return found

def book(identifier, ocr=False):
    item = json.loads(fetch(f'https://archive.org/metadata/{identifier}') or b'{}')
    meta = item.get('metadata', {})
    hocr = fetch(f'https://archive.org/download/{identifier}/{identifier}_hocr.html')
    numbers = json.loads(fetch(f'https://archive.org/download/{identifier}/{identifier}_page_numbers.json') or b'{}').get('pages', [])
    if hocr is None: return meta, tesseract(identifier, item.get('files', [])) if ocr else None, numbers
    parser = Hocr(); parser.feed(hocr.decode('utf-8', 'replace'))
    return meta, parser.pages, numbers

def tesseract(identifier, files):
    """Pages of the item's PDF read with Tesseract's Kannada model, page n of the PDF being page n of the scan."""
    global OCR_LEFT
    pdf = next((f['name'] for f in files if f['name'].lower().endswith('.pdf')), None)
    if not pdf or OCR_LEFT < 1 or not shutil.which('tesseract'): return None
    OCR_LEFT -= 1  # a book takes Tesseract several minutes, so each run reads only a few
    with tempfile.TemporaryDirectory() as d:
        with open(f'{d}/book.pdf', 'wb') as f: f.write(fetch(f'https://archive.org/download/{identifier}/' + urllib.parse.quote(pdf)))
        subprocess.run(['pdftoppm', '-r', '300', '-gray', '-png', f'{d}/book.pdf', f'{d}/p'], check=True)
        def read(img):
            p = Hocr(); p.feed(subprocess.run(['tesseract', img, '-', '-l', 'kan', 'hocr'], capture_output=True, text=True, check=True).stdout)
            return p.pages[0] if p.pages else []
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
            return list(pool.map(read, sorted(glob.glob(f'{d}/p-*.png'))))

one = lambda v: (v[0] if isinstance(v, list) else v or '').strip()

def cited():
    """Identifiers and book names the files in data-sources already use."""
    ids, names = set(), set()
    for path in glob.glob('data-sources/*.json') + glob.glob('data-sources/songs/*.json'):
        with open(path, encoding='utf-8') as f: data = json.load(f)
        ids |= {m[1] for v in data.get('vachanas', []) if (m := re.search(r'/details/([^/]+)', v.get('url', '')))}
        names |= {b['book_volume'] for b in data.get('books', [])}
    return ids, names

def language(decision):
    """A decision may name the songs' language or dialect, as in "import ಸುಗ್ಗಿ ಹಾಡು ಭಾಷೆ:ಕೊಡವ". Gives the decision without it, and the language."""
    words = decision.split()
    return ' '.join(w for w in words if not w.startswith('ಭಾಷೆ:')), next((w[len('ಭಾಷೆ:'):] for w in words if w.startswith('ಭಾಷೆ:')), '')

def write(identifier, decision, folder, ocr, study=False):
    decision, lang = language(decision)
    meta, pages, numbers = book(identifier, ocr)
    if pages is None: return f'{identifier}: the Archive has no OCR for it' + ('' if ocr else '; it waits for a run with Tesseract')
    whole = decision.split()[1:2] == ['whole']
    if whole: decision = decision.replace(' whole', '', 1)
    found, seen = (ballads(pages, one(meta.get('title')) or identifier), len(pages)) if whole else songs(pages)
    title = one(meta.get('title')) or identifier
    if study and not whole: found = [(i, t) for i, text in found if (t := unprose(text, title))]
    if not found: return f'{identifier}: none of {seen} blocks read as a song'
    ids, names = cited()
    volume = title if title not in names else f'{title} ({identifier})'
    kind = decision[len('import'):].strip() or UNSORTED
    if kind != UNSORTED and kind not in KINDS: return f'{identifier}: "{kind}" is not a kind in data-sources/kinds.json'
    leaf = lambda i: (numbers[i].get('pageNumber') if i < len(numbers) else '') or f'n{i}'
    data = {
        'books': [{'book_name': title, 'book_volume': volume, 'author': one(meta.get('creator')), 'publisher': one(meta.get('publisher')), 'published_year': one(meta.get('date'))[:4]}],
        'people': [{'name': kind, 'book': volume, 'information': 'ಯಾವ ಬಗೆಯ ಹಾಡು ಎಂದು ಇನ್ನೂ ಗುರುತಿಸಿಲ್ಲ.' if kind == UNSORTED else ''}],
        'vachanas': [{'book': volume, 'poet': kind, 'number': n, 'page': str(leaf(i)), 'url': f'https://archive.org/details/{identifier}/page/n{i}', 'text': text, **({'language': lang} if lang else {})}
                     for n, (i, text) in enumerate(found, 1)],
    }
    with open(os.path.join(folder, identifier + '.json'), 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=1)
    return f'{identifier}: {len(found)} songs from {seen} blocks'

def main(args):
    if args[0] == '--unprose':  # take the prose out of song files already written
        for f in args[1:]:
            d = json.load(open(f, encoding='utf-8'))
            before = len(d['vachanas'])
            for v in d['vachanas']: v['text'] = unprose(v['text'], d['books'][0]['book_name'])
            d['vachanas'] = [v for v in d['vachanas'] if v['text']]
            with open(f, 'w', encoding='utf-8') as out: json.dump(d, out, ensure_ascii=False, indent=1)
            print(f'{f}: {before - len(d["vachanas"])} of {before} blocks were prose')
        return
    survey = args[0] == '--survey'
    if survey: args = args[1:]
    global OCR_LEFT
    if args[0] == '--ocr': OCR_LEFT, args = int(args[1]), args[2:]
    rows = list(csv.DictReader(open(args[0], newline='', encoding='utf-8')))
    if survey:
        def look(r):
            try: _, pages, _ = book(r['identifier'])
            except OSError: pages = None
            found, seen = songs(pages) if pages else ([], 0)
            print(r['identifier'], len(found), flush=True)
            return {'kind': r['kind'], 'identifier': r['identifier'], 'title': r['title'], 'creator': r['creator'], 'date': r['date'][:4],
                    'licenseurl': r['licenseurl'], 'sok': 'yes' if 'ServantsOfKnowledge' in r['collection'] else '',
                    'hocr': 'yes' if pages else 'no', 'pages': len(pages or []), 'blocks': seen, 'songs': len(found),
                    'sample': found[len(found) // 2][1].replace('\n', ' / ') if found else ''}
        todo = [r for r in rows if r['mediatype'] == 'texts' and r['kind'] in ('song-book', 'related', 'study', 'thesis')]
        with concurrent.futures.ThreadPoolExecutor(4) as pool: out = list(pool.map(look, todo))
        with open(args[1], 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
        return
    os.makedirs(args[1], exist_ok=True)
    ids, _ = cited()
    for r in rows:
        decision = r['decision'].strip()
        if not decision.startswith('import') or r['mediatype'] != 'texts': continue
        if r['identifier'] in ids or os.path.exists(os.path.join(args[1], r['identifier'] + '.json')): continue
        try:
            result = write(r['identifier'], decision, args[1], OCR_LEFT > 0, r['kind'] in ('study', 'thesis'))
            print(result, flush=True)
        except OSError as e: print(f'{r["identifier"]}: skipped this time, {e}')  # the next run tries again

def check():
    page = """<div class='ocr_page'><p class='ocr_par'><span class='ocr_line'><span class='ocrx_word' title='x_wconf 95'>೧೨</span></span></p>
      <p class='ocr_par'><span class='ocr_line'><span class='ocrx_word' title='x_wconf 90'>ಸಣ್ಣಂಗಿ</span> <span class='ocrx_word' title='x_wconf 88'>ಸರದಾರ</span></span>
        <span class='ocr_line'><span class='ocrx_word' title='x_wconf 92'>ಚಿನ್ನದಾ</span> <span class='ocrx_word' title='x_wconf 91'>ಚೌಕ</span></span></p>
      <p class='ocr_par'><span class='ocr_line'><span class='ocrx_word' title='x_wconf 40'>ಾಕ್ಷ</span> <span class='ocrx_word' title='x_wconf 30'>ರ</span></span>
        <span class='ocr_line'><span class='ocrx_word' title='x_wconf 35'>ಿಮಿ</span></span></p></div>"""
    p = Hocr(); p.feed(page)
    assert songs(p.pages) == ([(0, 'ಸಣ್ಣಂಗಿ ಸರದಾರ\nಚಿನ್ನದಾ ಚೌಕ')], 2), songs(p.pages)
    assert len(re.findall(r'[೦-೯]+', '೬೨ ಚೆಲುವೆಯು ೬೩, ಸಾಲ ೬೪, ಸೆರಗು')) > 2
    assert PROSE.search('ಕಾಣುತ್ತೇವೆ.') and not PROSE.search('ಬಂದಾನೆ')
    assert FRONT.search('ಮೈಸೂರು ವಿಶ್ವವಿದ್ಯಾನಿಲಯ ಪ್ರಕಟಣೆ') and not INNER.findall('ಬಂದಾನೊ ..... ತಂಗಿ.')
    assert len(INNER.findall('ಅವರು ಬಂದರು, ಹೋದರು. ಆಮೇಲೆ')) == 2
    assert GLOSS.search('ಕೆಂದಾವು - ಕೆಂಪು ಬಣ್ಣದ ಹಸು') and not GLOSS.search('ಗಾಳಿ ನಾನಲ್ಲ ಪೀಡೇಯು ನಾನಲ್ಲ')
    assert VERSE_NO.sub(end, 'ಹೋಗಿರುವಾರ ೭೮') == 'ಹೋಗಿರುವಾರ'
    assert MARK.sub('', VERSE_NO.sub(end, 'ಮುಂದೆ ನಿಂತಿರಲು ನುಡಿಸಿದ | ೩॥\nಹೆಗ್ಗಿ* ಬೆಡ್ನಾರಾ*')) == 'ಮುಂದೆ ನಿಂತಿರಲು ನುಡಿಸಿದ ॥\nಹೆಗ್ಗಿ ಬೆಡ್ನಾರಾ'
    w = lambda t: [[(x, 90) for x in l.split()] for l in t.split('/')]
    book = [[w('ಮುನ್ನುಡಿ ಬರೆದವರು ಹೇಳುವುದೇನೆಂದರೆ ಇದೊಂದು ಒಳ್ಳೆಯ ಪುಸ್ತಕ ಎಂದು ನಾವು ತಿಳಿದಿದ್ದೇವೆ.')],
            [w('ಕೆರೆ ಹೊನ್ನಮ್ಮ'), w('ಹಿರಿಯವರು ಬೊಮ್ಮಣ್ಣ/ಕಿರಿಯವರು ನಿಂಗಣ್ಣ'), w('ಅವರು ಕೂತು ಮಾತಾಡುತಾರೆ')],
            [w('ಕೆರೆ ಹೊನ್ನಮ್ಮ ಮತ್ತು ಇತರ ಲಾವಣಿಗಳು'), w('ನಾವು ಮದುವೆಯಾದವಲ್ಲ/ನಿನಗೆ ಮದುವೆಯೆಂಬ ಸಂತಸ'), w('೧೦')],
            [w('ಕೆರೆ ಹೊನ್ನನ್ಮು ೧೧'), w('ಮದುವೆಯಾದರೆ ನಮ್ಮ ಜೊತೇಲಿ ಬರಬೇಕು')],
            [w('ಬಾಣಾವತಿ ದೊರೆ'), w('ಬಾಣಾವತಿ ಪಟ್ಟಣದಲ್ಲಿ/ಒಬ್ಬ ದೊರೆ ಇದ್ದನು'), w('ಅವನಿಗೆ ಏಳು ಮಕ್ಕಳು'), w('ಏಳು ಮಕ್ಕಳು ಹಸುವ ಕಾದರು'), w('ಹಸುವ ಕಾದು ಮನೆಗೆ ಬಂದರು')],
            [w('ಬಾಣಾವೆತಿ ದೊರೆ ೧೫'), w('ಹೀಗೆ ಮುಗಿಯಿತು ಕತೆಯು')]]
    for page in book[1:]: page += [w('ಅವರು ಮುಂದಕೆ ಹೋದರು/ನಾವು ಹಿಂದಕೆ ಬಂದೆವು')] * 10
    got = ballads(book, 'ಕೆರೆ ಹೂನ್ನಮ್ಮ ಮತ್ತು ಇತರ ಲಾವಣಿಗಳು')
    assert [i for i, _ in got] == [1, 4] and got[0][1].count('\n\n') == 33 and 'ಮುನ್ನುಡಿ' not in got[0][1] and 'ಹೀಗೆ ಮುಗಿಯಿತು ಕತೆಯು' in got[1][1], got
    song = 'ಕೋಲು ಕೋಲೆನ್ನ ಕೋಲೆ ರನ್ನದ ಕೋಲೆ\nಬಾರಮ್ಮ ತಂಗಿ ಬಾಗಿಲ ತೆರೆಯೆ'
    essay = 'ಈ ಹಾಡಿನಲ್ಲಿ ತವರಿನ ನೆನಪನ್ನು ಹೆಣ್ಣುಮಗಳು ಹೇಳಿಕೊಳ್ಳುತ್ತಾಳೆ ಎಂಬುದನ್ನು ನಾವು ಕಾಣಬಹುದು. ಇಂತಹ ಹಾಡುಗಳು\nಹಳ್ಳಿಗಳಲ್ಲಿ ಹೆಚ್ಚಾಗಿ ಕಂಡುಬರುತ್ತವೆ.'
    assert unprose(f'{essay}\n{song}', 'ಜಾನಪದ') == song and unprose(f'ಜಾನಪದ ೪೨\n{song}', 'ಜಾನಪದ') == song
    assert unprose(essay) is None and unprose('೧. ಜೋಗುಳದ ಹಾಡುಗಳು\n೨. ಬೀಸುವ ಕಲ್ಲಿನ ಪದಗಳು') is None and unprose(song) == song
    assert BAD.search('ಾಕ') and BAD.search('ಕಾೆ') and not BAD.search('ಕಾಕೆ ಹಿಂಡು')

if __name__ == '__main__':
    check()
    if sys.argv[1:] != ['--check']: main(sys.argv[1:])
