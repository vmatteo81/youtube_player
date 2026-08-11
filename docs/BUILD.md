# Build Windows

## Prerequisiti

- Python 3.10+ consigliato
- `pip`
- Connessione Internet (per le dipendenze)

## Build

Dalla root del repository:

```bash
pip install -r requirements.txt
pyinstaller --clean --noconfirm YouTubePlayerFunzionante.spec
```

Eseguibile generato:

```
dist\YouTubePlayer.exe
```

## Problemi comuni

### Accesso negato su `YouTubePlayer.exe`

Chiudi tutte le finestre dell'app e rilancia la build.

### Python / pip non trovati

Reinstalla Python da [python.org](https://www.python.org/) selezionando **Add Python to PATH**.

### Login non persistente dopo la build

Controlla che nell'exe sia presente il codice aggiornato (`private_mode=False`, profilo in `%USERPROFILE%\.youtube_player\webview2_profile\`). Se serve, rifai la build dopo aver chiuso l'app.
