# YouTube Player

App Windows che apre YouTube in una finestra dedicata, con login persistente e interfaccia minimal.

![YouTube Player](docs/screenshot.png)

## Caratteristiche

- Finestra nativa basata su **Edge WebView2**
- **Login e cookie persistenti** (non serve riloggarsi ogni giorno)
- Barra YouTube nascosta: riappare passando il mouse in alto
- Titolo finestra che si nasconde quando non serve
- Eseguibile standalone (non richiede Python)

## Requisiti

- Windows 10 o superiore
- [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) (di solito già presente su Windows 11)
- Connessione Internet

## Uso rapido (eseguibile)

1. Apri `dist\YouTubePlayer.exe`
2. Alla prima esecuzione accetta i cookie e fai login su YouTube
3. Chiudi e riapri: la sessione resta salvata

I dati del browser restano in:

```
%USERPROFILE%\.youtube_player\webview2_profile\
```

Log di sessione (utile in caso di problemi):

```
%USERPROFILE%\.youtube_player\session.log
```

## Sviluppo (Python)

```bash
pip install -r requirements.txt
python youtube_player.py
```

Dipendenza principale: `pywebview` (renderer `edgechromium`).

## Linux

Su Linux l'app usa Google Chrome con un profilo dedicato
(`~/.youtube_player/chrome_profile`), perché Google blocca il login dai browser
incorporati. Non servono pacchetti Python:

```bash
python3 youtube_player_linux.py
```

L'estensione inclusa nasconde la barra di YouTube e fa sì che lo schermo intero
del player (pulsante, tasto `f`, doppio click) riempia solo la finestra, senza
occupare tutto il monitor; si esce con `Esc`. Per il vero schermo intero usa
`F11`.

Si installa una sola volta. Apri una finestra normale di Chrome sul profilo
dell'app:

```bash
google-chrome --user-data-dir="$HOME/.youtube_player/chrome_profile" --new-window
```

Scrivi `chrome://extensions` nella barra degli indirizzi (Chrome non permette di
aprirla da riga di comando), attiva la modalità sviluppatore e carica la cartella
`chrome_extension` ("Carica estensione non pacchettizzata"). Dopo un
aggiornamento dei file, premi il pulsante di ricarica dell'estensione nella
stessa pagina e riavvia l'app.

## Build dell'eseguibile

Vedi [docs/BUILD.md](docs/BUILD.md).

In sintesi:

```bash
pip install -r requirements.txt
pyinstaller --clean --noconfirm YouTubePlayerFunzionante.spec
```

L'output sarà in `dist\YouTubePlayer.exe`.

## Note

- Il salvataggio cookie richiede `private_mode=False` e un `storage_path` dedicato (già configurati nell'app).
- Se il login non resta, chiudi tutte le istanze dell'app e verifica in `session.log` la riga `private_mode=False`.
- Su Windows, durante la build chiudi `YouTubePlayer.exe` se è aperto, altrimenti PyInstaller non può sovrascrivere il file.

## Licenza

Vedi [LICENSE](LICENSE).
