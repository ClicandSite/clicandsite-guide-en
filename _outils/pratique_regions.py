#!/usr/bin/env python3
"""Bloc « Pratique sur place » en haut de chaque page région : liens vers les pages Idées
utiles une fois sur place (aéroport, train, quand il pleut, le dimanche, Noël…).
Réécrit entre <!-- pratique:debut --> et <!-- pratique:fin -->. Idempotent.
Lancé par maj_accueil.py ; à la main : python3 _outils/pratique_regions.py [dossier]"""
import html, json, os, re, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
EN = os.path.isdir(os.path.join(ROOT, 'ideas'))
IDEES = 'ideas' if EN else 'idees'
idx = json.load(open(os.path.join(ROOT, 'assets', 'search.json'), encoding='utf-8'))
pages = [x for x in idx if x['u'].startswith(f'/{IDEES}/') and x['u'].count('/') == 3]
# libellés courts : ceux des cartes de la page Idées (« Nice le dimanche »…), sinon le titre
hub = open(os.path.join(ROOT, IDEES, 'index.html'), encoding='utf-8').read()
court = {re.sub(r'^\.\./(idees|ideas)/', '', h).strip('/'): html.unescape(n) for h, n in
         re.findall(r'<a href="([^"]+)">\s*<div class="card__face">.*?<span class="card__name">([^<]+)</span>', hub, flags=re.S)}
ORDRE = [r'aeroport|airport', r'train|rer-|bus', r'pleut|rainy', r'dimanche|sunday', r'ski']
def rang(p):
    slug = p['u'].split('/')[2]
    return (next((i for i, m in enumerate(ORDRE) if re.search(m, slug)), len(ORDRE)), court.get(slug, p['t']))
pages.sort(key=rang)

# dossier région -> motif sur l'adresse de la page Idées
REG_FR = {
    'cote-d-azur': r'cannes|nice|antibes|menton|monaco|cote-d-azur',
    'paris': r'paris|orly|cdg|beauvais|versailles|disneyland|fontainebleau',
    'alsace': r'alsace|colmar|strasbourg|bale',
    'aquitaine': r'bordeaux|saint-emilion',
    'pays-basque': r'biarritz|bayonne',
    'provence': r'marseille|aix-en|avignon',
    'alpes': r'ski', 'pyrenees': r'ski',
    'normandie': r'mont-saint-michel',
}
REG_EN = {
    'french-riviera': r'cannes|nice|antibes|menton|monaco|riviera',
    'paris': r'paris|orly|cdg|beauvais|versailles|disneyland|fontainebleau',
    'alsace': r'alsace|colmar|strasbourg|basel',
    'aquitaine': r'bordeaux|saint-emilion',
    'basque-country': r'biarritz|bayonne',
    'provence': r'marseille|aix-en|avignon',
    'french-alps': r'ski', 'pyrenees': r'ski',
    'normandy': r'mont-saint-michel',
}
css = ('<style>.prat{margin-top:1.5rem}.prat h2{font:400 1.25rem/1.2 var(--serif);color:var(--encre);margin:0 0 .6rem}'
       '.prat ul{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0;margin:0}'
       '.prat a{display:inline-block;padding:.4rem .85rem;border:1px solid var(--trait);border-radius:999px;'
       'background:var(--blanc);color:var(--encre);text-decoration:none;font-size:.92rem}.prat a:hover{border-color:var(--encre)}</style>')
titre = 'Useful once you are there' if EN else 'Pratique, une fois sur place'
n = 0
for reg, motif in (REG_EN if EN else REG_FR).items():
    f = os.path.join(ROOT, reg, 'index.html')
    if not os.path.exists(f): continue
    s = open(f, encoding='utf-8').read()
    sel = [p for p in pages if re.search(motif, p['u'].split('/')[2])]
    s = re.sub(r'<!-- pratique:debut -->.*?<!-- pratique:fin -->\n?', '', s, flags=re.S)
    if sel:
        li = ''.join(f'<li><a href="..{p["u"]}">{html.escape(court.get(p["u"].split("/")[2], p["t"]))}</a></li>' for p in sel)
        blk = (f'<!-- pratique:debut -->{css}<section class="wrap prat" aria-labelledby="prat-t">'
               f'<h2 id="prat-t">{titre}</h2><ul>{li}</ul></section><!-- pratique:fin -->\n')
        # juste après le premier paragraphe d'introduction qui suit le fil d'Ariane
        c = s.index('</nav>', s.index('class="crumbs')) + len('</nav>')
        i = s.find('</section>', c)
        if i < 0: continue
        i += len('</section>')
        s = s[:i] + '\n' + blk + s[i:].lstrip('\n')
        n += 1
    open(f, 'w', encoding='utf-8').write(s)
print('pratique sur place : %d pages régions' % n)
