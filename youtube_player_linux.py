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

# Su Wayland Chrome assegna questo app_id alla finestra --app di YouTube.
APP_ID = 'chrome-www.youtube.com__-Default'


def escape_desktop(valore):
    return valore.translate(str.maketrans({'\\': r'\\', '\n': r'\n', '\t': r'\t', '\r': r'\r'}))


def scrivi_se_cambiato(percorso, contenuto):
    try:
        if percorso.read_bytes() == contenuto:
            return
    except FileNotFoundError:
        pass
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.write_bytes(contenuto)


def installa_voce_menu():
    dati = Path(os.environ.get('XDG_DATA_HOME', ''))
    if not dati.is_absolute():
        dati = Path.home() / '.local' / 'share'
    script = Path(__file__).resolve()
    icona = dati / 'icons/hicolor/128x128/apps/youtube-player.png'
    desktop = dati / 'applications' / f'{APP_ID}.desktop'

    # Prima le escape dell'argomento Exec, poi quelle del valore .desktop.
    argomento = str(script).translate(str.maketrans({c: '\\' + c for c in '\\"`$'}))
    exec_path = escape_desktop(argomento.replace('%', '%%'))
    contenuto = (
        '[Desktop Entry]\n'
        'Type=Application\n'
        'Name=YouTube Player\n'
        'Comment=YouTube in una finestra dedicata\n'
        f'Exec=python3 "{exec_path}"\n'
        f'Icon={escape_desktop(str(icona))}\n'
        'Terminal=false\n'
        'Categories=AudioVideo;Video;\n'
        f'StartupWMClass={APP_ID}\n'
    )
    scrivi_se_cambiato(icona, script.with_name('youtube_icon.png').read_bytes())
    scrivi_se_cambiato(desktop, contenuto.encode('utf-8'))


def main():
    browser = next((p for p in map(shutil.which, BROWSERS) if p), None)
    if not browser:
        sys.exit('Google Chrome non trovato: installalo per usare YouTube Player.')
    PROFILE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        installa_voce_menu()
    except OSError as errore:
        print(f'Avviso: impossibile installare icona e voce di menu: {errore}', file=sys.stderr)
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
