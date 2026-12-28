import importlib.util, json, os
spec = importlib.util.spec_from_file_location('w', 'scripts/import-wikisource.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
os.makedirs('dump', exist_ok=True)
for i, t in enumerate(['ಲಾವಣಿಗಳು', 'ಹಲಗಲಿಯ ಬೇಡರು', 'ಎಲ್ಲೋ ಜೋಗಪ್ಪ ನಿನ್ನ ಅರಮಾನೆ', 'ಮೈಸೂರು ವಿಶ್ವವಿದ್ಯಾನಿಲಯ ವಿಶ್ವಕೋಶ/ಕೊಂತಿ ಪುಜೆ']):
    res = w.api(action='parse', page=t, prop='text|wikitext', redirects=1)['parse']
    open(f'dump/{i}.html', 'w', encoding='utf-8').write(res['text'])
    open(f'dump/{i}.wiki', 'w', encoding='utf-8').write(res['wikitext'])
    print(t, len(res['text']), len(res['wikitext']))
