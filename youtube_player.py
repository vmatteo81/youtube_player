#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Player - Versione Semplificata
"""

import sys
from pathlib import Path
import time
import threading

# Configura encoding per Windows
if sys.platform == 'win32':
    import io
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass
    
    # Per controllare il titolo della finestra su Windows
    try:
        import ctypes
        HAS_WIN32 = True
    except:
        HAS_WIN32 = False
else:
    HAS_WIN32 = False

# Profilo browser persistente (cookie login/consenso YouTube).
# IMPORTANTE: pywebview di default usa private_mode=True e NON salva i cookie.
# Serve private_mode=False + storage_path esplicito in webview.start().
APP_DIR = Path.home() / '.youtube_player'
USER_DATA_DIR = APP_DIR / 'webview2_profile'
LOG_FILE = APP_DIR / 'session.log'
USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

# UA Edge reale: Google/YouTube a volte trattano male l'UA embedded di WebView2
EDGE_USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0'
)


def _log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass


import webview

class YouTubePlayer:
    def __init__(self):
        self.window = None
        self.title_hidden = False
        self.mouse_timeout = None
        self.hide_delay = 3  # Secondi prima di nascondere il titolo
        self.window_handle = None
        self.monitor_thread = None
        self.monitor_running = False
        self.last_mouse_time = time.time()
        self.title_bar_height = 40  # Altezza approssimativa della barra del titolo
        
    def get_hide_bar_script(self):
        """Script per nascondere la barra superiore di YouTube"""
        return """
        (function() {
            if (window.__ytPlayerHideBar) return;
            window.__ytPlayerHideBar = true;
            let hideTimeout;
            let isMouseInTopArea = false;
            const topAreaHeight = 80;
            
            function hideTopBar() {
                ['ytd-masthead', '#masthead-container', 'ytd-app #header'].forEach(selector => {
                    document.querySelectorAll(selector).forEach(el => {
                        if (el) {
                            el.style.transition = 'opacity 0.3s ease-out';
                            el.style.opacity = '0';
                            el.style.pointerEvents = 'none';
                        }
                    });
                });
            }
            
            function showTopBar() {
                ['ytd-masthead', '#masthead-container', 'ytd-app #header'].forEach(selector => {
                    document.querySelectorAll(selector).forEach(el => {
                        if (el) {
                            el.style.transition = 'opacity 0.3s ease-in';
                            el.style.opacity = '1';
                            el.style.pointerEvents = 'auto';
                        }
                    });
                });
            }
            
            function handleMouseMove(e) {
                if (e.clientY < topAreaHeight) {
                    if (!isMouseInTopArea) {
                        isMouseInTopArea = true;
                        showTopBar();
                        clearTimeout(hideTimeout);
                    }
                } else {
                    if (isMouseInTopArea) {
                        isMouseInTopArea = false;
                        clearTimeout(hideTimeout);
                        hideTimeout = setTimeout(hideTopBar, 1500);
                    }
                }
            }
            
            function init() {
                document.addEventListener('mousemove', handleMouseMove);
                setTimeout(hideTopBar, 3000);
            }
            
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', init);
            } else {
                init();
            }
        })();
        """
    
    def hide_title(self):
        """Nasconde il titolo della finestra"""
        if self.window and not self.title_hidden:
            try:
                self.window.set_title('')
                self.title_hidden = True
            except:
                pass
    
    def show_title(self):
        """Mostra il titolo della finestra"""
        if self.window and self.title_hidden:
            try:
                self.window.set_title('YouTube Player')
                self.title_hidden = False
            except:
                pass
    
    def get_window_handle(self):
        """Ottiene l'handle della finestra Windows"""
        if not HAS_WIN32 or not self.window:
            return None
        
        try:
            # pywebview espone l'handle della finestra
            if hasattr(self.window, 'native_handle'):
                return self.window.native_handle()
            # Prova a trovare la finestra per titolo
            user32 = ctypes.windll.user32
            hwnd = user32.FindWindowW(None, 'YouTube Player')
            if hwnd == 0:
                # Prova con titolo vuoto
                hwnd = user32.FindWindowW(None, '')
            return hwnd if hwnd != 0 else None
        except:
            return None
    
    def set_window_icon(self):
        """Imposta l'icona della finestra su Windows"""
        if not HAS_WIN32:
            return
        
        try:
            icon_path = Path(__file__).parent / 'youtube_icon.ico'
            if not icon_path.exists():
                return
            
            hwnd = self.get_window_handle()
            if not hwnd:
                # Riprova dopo un attimo
                def retry_set_icon():
                    time.sleep(0.5)
                    hwnd = self.get_window_handle()
                    if hwnd:
                        self._apply_icon(hwnd, str(icon_path))
                
                threading.Thread(target=retry_set_icon, daemon=True).start()
                return
            
            self._apply_icon(hwnd, str(icon_path))
        except Exception as e:
            print(f"[AVVISO] Impossibile impostare l'icona: {e}")
    
    def _apply_icon(self, hwnd, icon_path):
        """Applica l'icona alla finestra"""
        try:
            import ctypes
            from ctypes import wintypes
            
            # Costanti
            WM_SETICON = 0x0080
            ICON_BIG = 1
            ICON_SMALL = 0
            
            # Carica l'icona usando LoadImage
            LR_LOADFROMFILE = 0x0010
            IMAGE_ICON = 1
            
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            
            # Carica l'icona grande (32x32)
            hicon_large = user32.LoadImageW(
                None,
                icon_path,
                IMAGE_ICON,
                0, 0,
                LR_LOADFROMFILE
            )
            
            # Carica l'icona piccola (16x16)
            hicon_small = user32.LoadImageW(
                None,
                icon_path,
                IMAGE_ICON,
                16, 16,
                LR_LOADFROMFILE
            )
            
            if hicon_large:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_large)
            if hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
        except Exception as e:
            print(f"[AVVISO] Errore nell'applicare l'icona: {e}")
    
    def is_mouse_over_title_bar(self):
        """Controlla se il mouse è sopra la barra del titolo della finestra"""
        if not HAS_WIN32:
            return False
        
        try:
            hwnd = self.get_window_handle()
            if not hwnd:
                return False
            
            user32 = ctypes.windll.user32
            
            # Struttura POINT
            class POINT(ctypes.Structure):
                _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
            
            # Struttura RECT
            class RECT(ctypes.Structure):
                _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                           ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
            
            point = POINT()
            user32.GetCursorPos(ctypes.byref(point))
            
            # Ottieni il rettangolo della finestra
            rect = RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            
            # Controlla se il punto è dentro la barra del titolo (parte superiore)
            return (rect.left <= point.x <= rect.right and 
                    rect.top <= point.y <= rect.top + self.title_bar_height)
        except:
            return False
    
    def monitor_mouse(self):
        """Monitora la posizione del mouse e nasconde/mostra il titolo"""
        self.monitor_running = True
        while self.monitor_running:
            try:
                if self.window:
                    if self.is_mouse_over_title_bar():
                        # Mouse sopra la barra del titolo: mostra il titolo
                        self.last_mouse_time = time.time()
                        if self.title_hidden:
                            self.show_title()
                    else:
                        # Mouse non sopra la barra del titolo: controlla se nascondere
                        elapsed = time.time() - self.last_mouse_time
                        if elapsed > self.hide_delay:
                            if not self.title_hidden:
                                self.hide_title()
                time.sleep(0.1)  # Controlla ogni 0.1 secondi per maggiore responsività
            except:
                time.sleep(1)
    
    def _verify_cookies(self):
        """Controlla che i cookie vengano davvero letti dal profilo persistente."""
        try:
            cookies = self.window.get_cookies() or []
            names = []
            for c in cookies:
                try:
                    # SimpleCookie: una chiave per cookie
                    names.extend(list(c.keys()))
                except Exception:
                    names.append(str(c)[:80])
            _log(f"[COOKIE] count={len(cookies)} names={names[:20]}")
            if len(cookies) == 0:
                _log("[COOKIE] ATTENZIONE: nessun cookie in memoria "
                     "(accetta il consenso / fai login, poi chiudi e riapri)")
        except Exception as e:
            _log(f"[COOKIE] lettura fallita: {e}")

    def create_window(self):
        """Crea la finestra"""
        self.window = webview.create_window(
            'YouTube Player',
            'https://www.youtube.com',
            width=1000,
            height=700,
            min_size=(600, 400),
            resizable=True,
            fullscreen=False
        )

        def on_loaded():
            self._verify_cookies()
            try:
                self.window.evaluate_js(self.get_hide_bar_script())
                _log("[OK] Script barra YouTube iniettato")
            except Exception as e:
                _log(f"[AVVISO] Inject script: {e}")

        self.window.events.loaded += on_loaded
        
        # Imposta l'icona dopo la creazione della finestra (Windows)
        if HAS_WIN32:
            self.set_window_icon()
        
        # Icona + monitor mouse (dopo che la finestra esiste)
        def post_start():
            if HAS_WIN32:
                time.sleep(1)
                self.set_window_icon()
                time.sleep(2)
                self.last_mouse_time = time.time()
                self.monitor_thread = threading.Thread(target=self.monitor_mouse, daemon=True)
                self.monitor_thread.start()
                _log("[OK] Monitor mouse avviato")
            else:
                time.sleep(self.hide_delay)
                self.hide_title()
        
        threading.Thread(target=post_start, daemon=True).start()
    
    def run(self):
        """Avvia l'app"""
        _log("[DEBUG] Creazione finestra...")
        self.create_window()
        
        print("=" * 70)
        print("YouTube Player")
        print("=" * 70)

        # private_mode DEVE essere False altrimenti WebView2 non scrive i cookie su disco
        # (il DB Cookies resta a 0 e il banner consenso ricompare a ogni avvio).
        start_kwargs = {
            'debug': False,
            'private_mode': False,
            'storage_path': str(USER_DATA_DIR),
            'user_agent': EDGE_USER_AGENT,
        }
        _log(f"[DEBUG] storage_path={USER_DATA_DIR}")
        _log("[DEBUG] private_mode=False (cookie persistenti)")
        _log(f"[DEBUG] log file={LOG_FILE}")

        try:
            try:
                _log("[DEBUG] Avvio Edge WebView2...")
                webview.start(gui='edgechromium', **start_kwargs)
                _log("[DEBUG] Chiusura Edge WebView2")
            except Exception as e:
                _log(f"[AVVISO] Edge WebView2 non disponibile: {e}")
                _log("[DEBUG] Fallback renderer default...")
                webview.start(**start_kwargs)
                _log("[DEBUG] Chiusura renderer default")
        except Exception as e:
            _log(f"[ERRORE] {e}")
            import traceback
            traceback.print_exc()
            input("\nPremi INVIO...")
            sys.exit(1)

def main():
    try:
        player = YouTubePlayer()
        player.run()
    except KeyboardInterrupt:
        print("\nChiusura...")
    except Exception as e:
        print(f"\nERRORE: {e}")
        import traceback
        traceback.print_exc()
        input("\nPremi INVIO...")
        sys.exit(1)

if __name__ == '__main__':
    main()
