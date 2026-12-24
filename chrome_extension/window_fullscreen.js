// Schermo intero "dentro la finestra": sostituisce la Fullscreen API della
// pagina, così YouTube applica il proprio layout a schermo intero ma il video
// riempie solo la finestra. Deve girare nel mondo MAIN, a document_start.
(function() {
    if (window.__ytPlayerWindowFullscreen) return;
    window.__ytPlayerWindowFullscreen = true;
    let current = null;

    function setCurrent(el) {
        if (el === current) return;
        const target = el || current;
        current = el;
        ['fullscreenchange', 'webkitfullscreenchange'].forEach(name => {
            (target.isConnected ? target : document)
                .dispatchEvent(new Event(name, { bubbles: true, composed: true }));
        });
        window.dispatchEvent(new Event('resize'));
    }

    async function request() { setCurrent(this); }
    async function exit() { setCurrent(null); }

    function method(proto, names, value) {
        names.forEach(name => Object.defineProperty(proto, name,
            { value, configurable: true, writable: true, enumerable: true }));
    }

    function getter(names, get) {
        names.forEach(name => Object.defineProperty(Document.prototype, name,
            { get, configurable: true, enumerable: true }));
    }

    method(Element.prototype,
        ['requestFullscreen', 'webkitRequestFullscreen', 'webkitRequestFullScreen'], request);
    method(Document.prototype,
        ['exitFullscreen', 'webkitExitFullscreen', 'webkitCancelFullScreen'], exit);
    getter(['fullscreenElement', 'webkitFullscreenElement', 'webkitCurrentFullScreenElement'],
        () => current);
    getter(['fullscreen', 'webkitIsFullScreen'], () => current !== null);

    // Nel vero schermo intero è il browser a gestire Esc.
    window.addEventListener('keydown', e => {
        if (e.key !== 'Escape' || !current) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        setCurrent(null);
    }, true);
})();
