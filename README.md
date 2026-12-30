# YouTube Player

App per Windows e Linux che apre YouTube in una finestra dedicata, con login persistente e interfaccia minimal.

![YouTube Player](docs/screenshot.png)

## Caratteristiche

- Finestra dedicata: **Edge WebView2** su Windows, **Google Chrome** su Linux
- **Login e cookie persistenti** (non serve riloggarsi ogni giorno)
- Barra YouTube nascosta: riappare passando il mouse in alto
- Titolo finestra che si nasconde quando non serve (Windows)
- Su Windows si può compilare un eseguibile standalone, che poi non richiede Python

## Requisiti

**Windows**

- Windows 10 o superiore
- Python 3.10+ consigliato (per compilare l'eseguibile o avviare l'app dal sorgente)
- [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) (di solito già presente su Windows 11)

**Linux**

- Google Chrome
- Python 3

Serve inoltre una connessione Internet.

## Scaricare il progetto

```bash
git clone https://github.com/vmatteo81/youtube_player.git
cd youtube_player
```

In alternativa, su GitHub: **Code → Download ZIP**, poi estrai l'archivio.

Prosegui con [Windows](#windows) o [Linux](#linux).

## Windows

L'eseguibile non è incluso nel repository: va compilato una volta sola.

1. Segui [Build dell'eseguibile](#build-delleseguibile), poi apri `dist\YouTubePlayer.exe`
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

### Avvio dal sorgente (Python)

In alternativa, senza compilare:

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

Al primo avvio vengono aggiunte l'icona e la voce **YouTube Player** nel menu.
Se sposti la cartella, riavvia una volta lo script a mano per aggiornare la voce.
Per rimuoverle, elimina questi due file da `$XDG_DATA_HOME` (di norma `~/.local/share`):

- `icons/hicolor/128x128/apps/youtube-player.png`
- `applications/chrome-www.youtube.com__-Default.desktop`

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

Solo per Windows.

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
