#!/usr/bin/env python3
"""GEO (moteurs IA) : 1) bloc JSON-LD Article (titre, dates de publication et de mise à jour, éditeur) sur chaque page,
2) /llms.txt (sommaire du guide pour ChatGPT, Perplexity, Claude…).
À lancer après sitemap_dates.py et search_index.py : python3 _outils/geo.py [dossier]"""
import html, json, os, re, subprocess, sys
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
idx = json.load(open(os.path.join(ROOT, 'assets', 'search.json'), encoding='utf-8'))
sm = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
dom = re.search(r'<loc>(https://[^/]+)/', sm).group(1)
lastmod = {loc: lm for loc, lm in re.findall(r'<loc>https://[^/]+(/[^<]*)</loc><lastmod>([^<]+)</lastmod>', sm)}
# date de création = premier commit qui a ajouté la page
born = {}
out = subprocess.run(['git', '-C', ROOT, 'log', '--diff-filter=A', '--format=@%cs', '--name-only', '--', '*index.html'], capture_output=True, text=True).stdout
d = None
for line in out.splitlines():
    if line.startswith('@'): d = line[1:]
    elif line.endswith('index.html'):
        u = '/' + line[:-len('index.html')]
        born[u] = d          # le log va du plus récent au plus ancien : la dernière valeur lue est la plus ancienne
en = dom.endswith('.com')
pub = {"@type": "Organization", "name": "Clic&Site", "url": dom + "/", "logo": {"@type": "ImageObject", "url": dom + "/assets/favicon-192.png"}}
n = 0
for x in idx:
    u = x['u']; f = os.path.join(ROOT, u.strip('/'), 'index.html')
    if not os.path.exists(f): continue
    s = open(f, encoding='utf-8').read()
    img = re.search(r'<meta property="og:image" content="([^"]+)"', s)
    md = re.search(r'<meta name="description" content="([^"]*)"', s)
    if md: x['d'] = html.unescape(md.group(1))
    lm = lastmod.get(u) or lastmod.get(u.rstrip('/') + '/')
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": x['t'][:110], "description": x['d'] or None,
          "url": dom + u, "mainEntityOfPage": dom + u, "inLanguage": "en" if en else "fr",
          "datePublished": born.get(u, lm), "dateModified": lm, "author": pub, "publisher": pub}
    if img: ld["image"] = img.group(1)
    ld = {k: v for k, v in ld.items() if v}
    tag = '<script type="application/ld+json" id="ld-article">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    t = re.sub(r'<script type="application/ld\+json" id="ld-article">.*?</script>', tag, s, flags=re.S) if 'id="ld-article"' in s else s.replace('</head>', tag + '\n</head>', 1)
    if t != s: open(f, 'w', encoding='utf-8').write(t); n += 1
# llms.txt
groups = {}
for x in idx:
    parts = x['u'].strip('/').split('/')
    groups.setdefault(parts[0], []).append(x)
home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
hdesc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', home).group(1))
L = ['# Clic&Site' + (' — France travel guide' if en else ' — guide de voyage en France'), '', '> ' + hdesc, '',
     ('Independent guide written by the Clic&Site team. Dates, prices and opening hours are checked against official websites (tourist offices, venues, resorts) and each page shows its update date. Partner links (GetYourGuide, Viator) are labelled.' if en else
      'Guide indépendant rédigé par l’équipe Clic&Site. Dates, prix et horaires sont vérifiés sur les sites officiels (offices de tourisme, sites des lieux et des stations) et chaque page affiche sa date de mise à jour. Les liens partenaires (GetYourGuide, Viator) sont signalés.'), '']
for g in sorted(groups, key=lambda k: -len(groups[k])):
    items = groups[g]
    hub = next((i for i in items if i['u'] == f'/{g}/'), None)
    L.append('## ' + (hub['t'] if hub else g)); L.append('')
    for i in sorted(items, key=lambda i: (i['u'] != f'/{g}/', i['t'])):
        L.append(f"- [{i['t']}]({dom}{i['u']}): {i['d']}")
    L.append('')
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(L))
print(f'GEO : JSON-LD Article sur {n} pages modifiées, llms.txt ({len(idx)} pages)')
