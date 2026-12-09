#!/usr/bin/env python3
"""Range la page « Idées » (FR idees/, EN ideas/) en rubriques, avec un sommaire.
Récupère toutes les cartes de la page (y compris celles ajoutées en tête par les
passes automatiques), les classe d'après l'adresse, et réécrit le bloc entre
<!-- idees:debut --> et <!-- idees:fin -->. Idempotent.
Lancé par maj_accueil.py ; à la main : python3 _outils/ranger_idees.py [dossier]"""
import os, re, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
EN = os.path.isdir(os.path.join(ROOT, 'ideas'))
f = os.path.join(ROOT, 'ideas' if EN else 'idees', 'index.html')
s = open(f, encoding='utf-8').read()

# (ancre, titre FR, titre EN, motifs d'adresse)
RUB = [
    ('noel', 'Noël et Nouvel An', 'Christmas and New Year',
     r'noel|christmas|reveillon|new-years|25-decembre|cadeau'),
    ('ski', 'Ski', 'Skiing', r'ski'),
    ('pluie', 'Quand il pleut', 'On a rainy day', r'pleut|rainy'),
    ('dimanche', 'Le dimanche', 'On a Sunday', r'dimanche|sunday'),
    ('aeroports', 'Depuis l’aéroport', 'From the airport', r'aeroport|airport'),
    ('trajets', 'En train ou en bus', 'By train or bus', r'train|rer-|bus|tgv'),
    ('ou-partir', 'Où partir et quand', 'Where and when to go',
     r'ou-partir|where-to-go|vacances|holidays|valentin|hiver|winter'),
]
AUTRES = ('autres', 'Autres idées', 'More ideas')

# Zone à ranger : bloc balisé s'il existe, sinon la première section de cartes.
if '<!-- idees:debut -->' in s:
    a = s.index('<!-- idees:debut -->'); b = s.index('<!-- idees:fin -->') + len('<!-- idees:fin -->')
    # cartes ajoutées juste avant le bloc par une passe automatique (ul.cards ailleurs) : rien d'autre à faire,
    # liens_util insère dans le premier <ul class="cards">, qui est dans le bloc.
else:
    a = s.index('<section class="wrap"><ul class="cards">')
    b = s.index('</ul></section>', a) + len('</ul></section>')
zone = s[a:b]
cards = re.findall(r'<li class="card[^"]*">.*?</li>', zone, flags=re.S)
if not cards: sys.exit('aucune carte trouvée')

vus, groupes = set(), {r[0]: [] for r in RUB + [AUTRES]}
for c in cards:
    href = re.search(r'href="([^"]+)"', c).group(1)
    href = re.sub(r'^\.\./(idees|ideas)/', '', href)   # même page, deux écritures possibles
    if href in vus: continue          # doublon exact
    vus.add(href)
    for anc, _, _, motif in sorted(RUB, key=lambda r: r[0] != 'ski'):   # le ski passe avant Noël
        if re.search(motif, href): groupes[anc].append((href, c)); break
    else: groupes[AUTRES[0]].append((href, c))

nav, secs = [], []
for anc, tfr, ten, *_ in RUB + [AUTRES]:
    g = groupes[anc]
    if not g: continue
    g.sort(key=lambda x: x[0])        # ordre stable, alphabétique par adresse
    t = ten if EN else tfr
    nav.append(f'<li><a href="#{anc}">{t}</a></li>')
    secs.append(f'<section class="wrap idees-rub" aria-labelledby="{anc}"><h2 id="{anc}" class="sec-title">{t} '
                f'<span class="idees-n">{len(g)}</span></h2><ul class="cards">' + ''.join(c for _, c in g) + '</ul></section>')

css = ('<style>.idees-nav{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0;margin:0 0 .5rem}'
       '.idees-nav a{display:inline-block;padding:.45rem .9rem;border:1px solid var(--trait);border-radius:999px;'
       'background:var(--blanc);color:var(--encre);text-decoration:none;font-size:.95rem}'
       '.idees-nav a:hover{border-color:var(--encre)}.idees-rub{scroll-margin-top:5rem}'
       '.idees-n{font:400 .9rem var(--sans);opacity:.55;vertical-align:middle}</style>')
lab = 'Jump to' if EN else 'Aller à'
blk = ('<!-- idees:debut -->' + css + f'<nav class="wrap" aria-label="{lab}"><ul class="idees-nav">' + ''.join(nav) + '</ul></nav>'
       + '\n'.join(secs) + '<!-- idees:fin -->')
s = s[:a] + blk + s[b:]
open(f, 'w', encoding='utf-8').write(s)
print('idées : %d cartes en %d rubriques' % (len(vus), len(secs)))
