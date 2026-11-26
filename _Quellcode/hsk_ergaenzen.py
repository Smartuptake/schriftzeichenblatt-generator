"""Übernimmt die geprüften Angaben der HSK-Zeichenübersicht (Prüfungsplan 2025, 3.088 Zeichen)
ins Wörterbuch des Generators: Pinyin (alle Lesungen), Deutsch, Englisch, Französisch
(FR seit 26.11.2026 aus …/hsk-zeichenuebersicht/fr/ausgabe_*.json, passend zu DE/EN; ohne Datei bleibt FR).
Quelle: ~/Documents/MM-Werkstatt/hsk-zeichenuebersicht/kuratiert/ausgabe_s*.json
Aufruf: python3 hsk_ergaenzen.py   (schreibt zeichendaten.json.gz neu; danach bauen.py)"""
import glob, gzip, json, os, pathlib, collections
here = pathlib.Path(__file__).parent
Q = os.path.expanduser('~/Documents/MM-Werkstatt/hsk-zeichenuebersicht/kuratiert')
data = json.load(gzip.open(here / 'zeichendaten.json.gz'))
FR = {}
for f in glob.glob(os.path.expanduser('~/Documents/MM-Werkstatt/hsk-zeichenuebersicht/fr/ausgabe_*.json')):
    FR.update(json.load(open(f, encoding='utf-8')))
D = data['d']; stat = collections.Counter()
for f in sorted(glob.glob(f'{Q}/ausgabe_s*.json')):
    for k in json.load(open(f, encoding='utf-8')):
        z = k['z']; alt = D.get(z) or {'p': '', 'pa': [], 'en': '', 'de': '', 'fr': ''}
        les = list(dict.fromkeys(k['pinyin'] + [s['py'] for s in k.get('spaeter') or []]))
        neu = dict(alt, p=les[0], pa=les[1:], de=k['de'], en=k['en'])
        if z in FR: neu['fr'] = FR[z]; stat['FR neu'] += 1
        if not alt.get('de'): stat['DE war leer'] += 1
        if set(les) - set([alt.get('p')] + (alt.get('pa') or [])): stat['Lesung ergänzt'] += 1
        if alt.get('p') != les[0]: stat['Hauptlesung geändert'] += 1
        if z not in D: stat['Zeichen neu'] += 1
        D[z] = neu; stat['übernommen'] += 1
with gzip.open(here / 'zeichendaten.json.gz', 'wt', encoding='utf-8') as g:
    json.dump(data, g, ensure_ascii=False, separators=(',', ':'))
print(dict(stat))
for z in '们行了长好':
    print(z, D[z])
