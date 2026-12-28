#!/usr/bin/env python3
"""Gives a kind to the songs in data-sources/songs/ that still wait under ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು, from the words in them:
   a refrain such as "ಜೋ ಜೋ" or "ಕೋಲು ಕೋಲೆ", or what the song is about, such as ಮಳೆರಾಯ or ತವರು. A song keeps waiting when
   no rule fits, when two rules of the same weight fit, or when it reads like prose. Songs that have a kind are not touched,
   so it can run again after every import, and a hand correction stays.
     python3 -I scripts/sort-kinds.py data-sources/songs"""
import glob, json, os, re, sys

UNSORTED = 'ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು'
INNER = re.compile(r'(?<!\.)[,.;](?!\.)(?=\s*\S)')  # a comma or stop inside a line, as import-archive.py counts them
PROSE = re.compile(r'(ತ್ತದೆ|ತ್ತವೆ|ತ್ತಾರೆ|ತ್ತೇವೆ|ತ್ತಿದೆ|ತ್ತಿವೆ|ವುದು|ವುದನ್ನು|ವುದಕ್ಕೆ|ಲಾಗಿದೆ|ಬಹುದು|ಗಿವೆ|ಸಿವೆ|ದ್ದಾರೆ|ದ್ದಾನೆ|ದ್ದಾಳೆ)[.,]?$')
# A refrain or a word for the work names the kind of song; it wins over what the song is about.
FORM = {
    'ಜೋಗುಳ': r'ಜೋ\s*ಜೋ|ಜೋಗುಳ|(^|\s)ಲಾಲಿ($|[\s,.!।॥|])|ಲಾಲೀ',
    'ಸೋಬಾನೆ': r'ಸೋಬಾನ|ಶೋಭಾನ',
    'ಕೋಲಾಟದ ಪದ': r'ಕೋಲು\s*ಕೋಲ|ಕೋಲಣ್ಣ\s*ಕೋಲ|ಕೋಲೆ\s*ಕೋಲ|ಕೋಲು\s*ಮಲ್ಲಿಗೆ|ಕೋಲಾಟ',
    'ಬೀಸುವ ಪದ': r'ಬೀಸುವ\s*ಕಲ್ಲ|ಬೀಸೋ\s*ಕಲ್ಲ|ಕಲ್ಲ\S*\s*ಬೀಸ|ಬೀಸಿದರೆ\s*ಬೀಳದು|ಬೀಸುವ\s*ಪದ',
    'ಕುಟ್ಟುವ ಪದ': r'ಒನಕೆ|ಒನಿಕೆ|ಕುಟ್ಟುವ|ಭತ್ತ\s*ಕುಟ್ಟ',
    'ಗೀಗೀ ಪದ': r'ಗೀಗೀ|ಗೀ\s*ಗೀ',
    'ಸವಾಲ್ ಜವಾಬ್': r'ಸವಾಲ|ಜವಾಬ',
    'ಡೊಳ್ಳಿನ ಪದ': r'ಡೊಳ್ಳಿನ|ಡೊಳ್ಳು\s*ಬಾರಿಸ|ಡೊಳ್ಳು\s*ಕುಣಿತ',  # not ಡೊಳ್ಳು ಹೊಟ್ಟೆ, Ganesha's belly
}
# What the song is about. Used only when no refrain fits, and only when one subject fits.
SUBJECT = {
    'ಮಳೆಯ ಹಾಡು': r'ಮಳೆ\s*ರಾಯ|ಮಳೆರಾಜ|ಮಳೆ\s*ಬಾರೋ|ಮಳೆ\s*ಬಾರೊ',
    'ಜೋಕುಮಾರನ ಹಾಡು': r'ಜೋಕುಮಾರ',
    'ಸುಗ್ಗಿ ಹಾಡು': r'ಸುಗ್ಗಿ',
    'ಎಲ್ಲಮ್ಮನ ಪದ': r'ಎಲ್ಲಮ್ಮ|ಯಲ್ಲಮ್ಮ|ಎಲ್ಲವ್ವ|ಯಲ್ಲವ್ವ|ರೇಣುಕ',
    'ಕೊಂತ್ಯಮ್ಮನ ಪದ': r'ಕೊಂತ್ಯಮ್ಮ|ಕೊಂತೆಮ್ಮ|ಕೊಂತೆವ್ವ|ಕೊಂತಿ\s*ಪೂಜೆ',
    'ಮದುವೆಯ ಹಾಡು': r'ಮದಲಿಂಗ|ಮದಲಗಿತ್ತಿ|ಮದುಮಗ|ಮದುವಣಿಗ|ಮದುವಣಗಿತ್ತಿ|ಹಸೆಗೆ|ಹಸೆಮಣೆ|ಧಾರೆ\s*ಎರೆ|ಬಾಸಿಂಗ',
    'ಬೇಸಾಯದ ಹಾಡು': r'ನೇಗಿಲ|ಬಿತ್ತನೆ|ಬಿತ್ತಿದ|ನಾಟಿ\s*ಮಾಡ|ಹರಗಿದ|ಕಳೆ\s*ಕೀಳ',
    'ಗರತಿ ಹಾಡು': r'ತವರ|ತೌರ',
}
FIRST_LINE = {'ಬಂಡಿ ಹಾಡು': r'ಬಂಡಿ'}  # "ಬಂಡಿ" further down is too often a passing word
# The heroes of the epics. A three-line song that names Draupadi or Chamundi only praises or alludes to them, so an epic needs a long song.
LONG = {
    'ಜನಪದ ಮಹಾಭಾರತ': r'ಪಾಂಡವ|ದ್ರೌಪದಿ|ದೌಪದಿ|ಕೌರವ|ದುರ್ಯೋಧನ',
    'ಮಂಟೇಸ್ವಾಮಿ ಕಾವ್ಯ': r'ಮಂಟೇಸ್ವಾಮಿ|ಮಂಟೆಸ್ವಾಮಿ|ಸಿದ್ದಪ್ಪಾಜಿ|ಸಿದ್ಧಪ್ಪಾಜಿ|ರಾಚಪ್ಪಾಜಿ',
    'ಮಲೆಮಹದೇಶ್ವರ ಕಾವ್ಯ': r'ಮಲೆ\S*\s*ಮಾದೇವ|ಮಾದಪ್ಪ|ಮಾದೇಶ್ವರ|ಮಹದೇಶ್ವರ|ಮಾದೇಸ್ವರ',
    'ಜುಂಜಪ್ಪನ ಕಾವ್ಯ': r'ಜುಂಜಪ್ಪ',
    'ಕುಮಾರರಾಮನ ಕಾವ್ಯ': r'ಕುಮಾರ\s*ರಾಮ|ಕಂಪಿಲರಾಯ',
    'ಮಾಳಿಂಗರಾಯನ ಕಾವ್ಯ': r'ಮಾಳಿಂಗರಾಯ',
    'ಮೈಲಾರಲಿಂಗನ ಕಾವ್ಯ': r'ಮೈಲಾರ',
    'ಬಿಳಿಗಿರಿರಂಗನ ಕಾವ್ಯ': r'ಬಿಳಿಗಿರಿ',
    'ಚಾಮುಂಡಿ ಕಥೆ': r'ಚಾಮುಂಡಿ|ಚಾಮುಂಡೇಶ್ವರಿ',
}
FORM, SUBJECT, FIRST_LINE, LONG = ({k: re.compile(v) for k, v in d.items()} for d in (FORM, SUBJECT, FIRST_LINE, LONG))


def prose(text):
    lines = [l for l in text.split('\n') if l.strip()]
    return (sum(bool(PROSE.search(w)) for w in text.split()) >= 2 or sum(map(len, lines)) / max(1, len(lines)) > 50
            or sum(len(INNER.findall(l)) for l in lines) >= max(2, len(lines) / 2) or sum(l.rstrip().endswith('.') and not l.rstrip().endswith('..') for l in lines) >= 2)


def kind(text):
    """The kind a song's words name, or None."""
    if prose(text): return None
    forms = {k for k, r in FORM.items() if r.search(text)}
    if forms: return forms.pop() if len(forms) == 1 else None
    lines = text.split('\n')
    subjects = {k for k, r in SUBJECT.items() if r.search(text)}
    subjects |= {k for k, r in FIRST_LINE.items() if r.search(lines[0])}
    subjects |= {k for k, r in LONG.items() if len(lines) >= 8 and r.search(text)}
    return subjects.pop() if len(subjects) == 1 else None


def main(folder):
    kinds = {k['name'][0] for g in json.load(open('data-sources/kinds.json', encoding='utf-8'))['groups'] for k in g['kinds']}
    assert set(FORM) | set(SUBJECT) | set(FIRST_LINE) | set(LONG) <= kinds, 'every rule names a kind in data-sources/kinds.json'
    counts = {}
    for path in sorted(glob.glob(os.path.join(folder, '*.json'))):
        data = json.load(open(path, encoding='utf-8'))
        changed = False
        for v in data['vachanas']:
            k = v.get('poet') == UNSORTED and v.get('text') and kind(v['text'])
            if not k: continue
            v['poet'] = k
            counts[k] = counts.get(k, 0) + 1
            changed = True
        if changed:
            with open(path, 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=1)  # as import-archive.py writes it
    left = sum(v['poet'] == UNSORTED for p in glob.glob(os.path.join(folder, '*.json')) for v in json.load(open(p, encoding='utf-8'))['vachanas'])
    for k, n in sorted(counts.items(), key=lambda x: -x[1]): print(f'{n}\t{k}')
    print(f'{sum(counts.values())} songs given a kind, {left} still waiting.')


def check():
    assert kind('ಜೋ ಜೋ ಕಂದಯ್ಯ\nಮಲಗು ನೀ') == 'ಜೋಗುಳ'
    assert kind('ಕೋಲು ಕೋಲೆ ಸುಗ್ಗಿಯ ಕೋಲೆ\nಬಂದಾವೆ') == 'ಕೋಲಾಟದ ಪದ'  # a refrain wins over a subject
    assert kind('ಜೋ ಜೋ ಕಂದ\nಸೋಬಾನವೆ') is None  # two refrains: can't tell
    assert kind('ತವರೂರ ದಾರಿಯಲಿ\nಮಳೆರಾಯ ಬಂದ') is None  # two subjects: can't tell
    assert kind('ದ್ರೌಪದಿಯ ಸೀರಿ ಸೆಳೆವಾಗ\nಹರಿ ಕಾಯ್ದ\nಮಾನವ') is None  # a short song only alludes
    assert kind('ಈ ಹಾಡುಗಳಲ್ಲಿ ತವರಿನ ನೆನಪು ಕಾಣುತ್ತದೆ. ಇದನ್ನು ಹೆಂಗಸರು ಹಾಡುತ್ತಾರೆ.') is None  # prose
    assert kind('ಬಂಡಿ ಬಂಡೀ ಚಂದ\nನೊಗ ಚಂದ') == 'ಬಂಡಿ ಹಾಡು' and kind('ಹೊಸ ಹಾಡು\nಬಂಡಿ ಬಂತು') is None
    assert kind('ಲಾಲಿಸು ಕಂದ') is None and kind('ಎಳ್ಳ ಹೊಲದಾಗಿರುವ, ಡೊಳ್ಳ ಹೊಟ್ಟಿಯ ಬೆನವ\nತಂದೀವಿ') is None
    assert kind('ಚಾಮುಂಡಿ ಮನೆಯ ಸೂರೆಲ್ಲಾ ಮಲ್ಲಿಗೆ\nಜಾಜಿ ಹೂವಿನ ತಲೆದಿಂಬು\nಒರಗವನೆ') is None
    assert kind('ಜುಂಜಪ್ಪ ಬಂದ\nತಂಗಿ ಅತ್ತಳು.\nಕಥೆ ಮುಗಿದಿಲ್ಲ.') is None  # a story retold in prose


if __name__ == '__main__':
    check()
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
