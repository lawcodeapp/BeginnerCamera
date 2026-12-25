#!/usr/bin/env python3
"""Tells Bing (which ChatGPT search and Copilot also draw on) and the other
IndexNow engines that pages changed. Run it by hand after a push is live:

    python3 tools/indexnow.py

It sends only the public URLs in sitemap.xml. 5540e8c77a55ea05ac9577c552edefa4.txt in the
root proves the site is ours; keep it there.
"""
import json, pathlib, re, urllib.request

KEY = '5540e8c77a55ea05ac9577c552edefa4'
ROOT = pathlib.Path(__file__).resolve().parent.parent
urls = re.findall(r'<loc>([^<]+)</loc><lastmod>', (ROOT / 'sitemap.xml').read_text())
body = json.dumps({'host': 'beginnercam.com', 'key': KEY, 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', body, {'Content-Type': 'application/json; charset=utf-8'})
with urllib.request.urlopen(req) as r:
    print(r.status, len(urls), 'pages sent')
