# -*- coding: utf-8 -*-
"""Avisa a los buscadores de IndexNow (Bing, Yandex, Seznam, Naver) de las páginas del sitemap.

Uso, después de publicar (git push) y de que GitHub Pages sirva la versión nueva:  python _src/indexnow.py
Google no usa IndexNow: a Google se le envía el sitemap desde Search Console.
"""
import json, os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

urls = re.findall(r'<loc>(.*?)</loc>', B.read(B.ROOT, 'sitemap.xml'))
data = {'host': 'www.faventsolutions.com', 'key': B.INDEXNOW, 'keyLocation': '%s/%s.txt' % (B.SITE, B.INDEXNOW), 'urlList': urls}
req = urllib.request.Request('https://api.indexnow.org/indexnow', json.dumps(data).encode('utf-8'),
                             {'Content-Type': 'application/json; charset=utf-8'})
with urllib.request.urlopen(req, timeout=30) as r:
    print(r.status, len(urls), 'direcciones enviadas')
