#!/usr/bin/env python3
"""Script per scaricare l'icona YouTube"""
import urllib.request
from pathlib import Path

# Prova vari URL per l'icona YouTube
icon_urls = [
    'https://www.google.com/s2/favicons?domain=youtube.com&sz=256',
    'https://www.youtube.com/favicon.ico',
    'https://s.ytimg.com/yts/img/favicon_144-vflWmzoXw.png'
]

icon_path = Path('youtube_icon.ico')

for icon_url in icon_urls:
    try:
        urllib.request.urlretrieve(icon_url, icon_path)
        print(f"Icona scaricata: {icon_path}")
        break
    except Exception as e:
        print(f"Tentativo fallito con {icon_url}: {e}")
        continue
else:
    print("Impossibile scaricare l'icona, verrà usata quella di default")

