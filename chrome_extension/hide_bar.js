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
