#!/usr/bin/env python3
"""YouTube Player per Linux.

Apre YouTube in una finestra dedicata di Google Chrome, con un profilo proprio.
Google rifiuta il login dai browser incorporati (Qt WebEngine), quindi qui si
usa il Chrome installato invece di pywebview. Nessuna dipendenza Python.
"""

import os
import shutil
import sys
from pathlib import Path

PROFILE_DIR = Path.home() / '.youtube_player' / 'chrome_profile'
BROWSERS = ('google-chrome', 'google-chrome-stable')


def main():
    browser = next((p for p in map(shutil.which, BROWSERS) if p), None)
    if not browser:
        sys.exit('Google Chrome non trovato: installalo per usare YouTube Player.')
    PROFILE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.execv(browser, [
        browser,
        '--app=https://www.youtube.com',
        f'--user-data-dir={PROFILE_DIR}',
        '--class=youtube-player',
        '--window-size=1000,700',
        '--no-first-run',
        '--no-default-browser-check',
        *sys.argv[1:],
    ])


if __name__ == '__main__':
    main()
