class MobileMenu {
    constructor() {
        this.DOM = {};
        this.DOM.btn = document.querySelector('.mobile-menu__btn');
        this.DOM.links = document.querySelectorAll('.mobile-menu__link');
        this.DOM.container = document.querySelector('#global-container');
        this.isTouchCapable = 'ontouchstart' in window;
        this.eventType = this.#getEventType();
        this.#addEvent();
    }

    #getEventType() {
        return this.isTouchCapable ? 'touchstart' : 'click';
    }

    #toggle() {
        const isOpen = this.DOM.container.classList.toggle('menu-open');
        // 開閉の状態を支援技術に伝える
        this.DOM.btn.setAttribute('aria-expanded', String(isOpen));
    }

    #handleLinkClick(e) {
        // タッチイベントが発生した場合、クリックイベントを無視
        if (this.isTouchCapable && e.type === 'click') return;
        // メニューを閉じる
        this.#toggle();
        // リンク先に遷移させる
        const href = e.currentTarget.getAttribute('href');
        window.location.href = href;
    }

    #addEvent() {
        // preventDefault() を呼ばないので passive にする(touchstart でスクロールを妨げない)
        this.DOM.btn.addEventListener(this.eventType, this.#toggle.bind(this), { passive: true });

        this.DOM.links.forEach(link => {
            // touchstart と click の両方のイベントを設定
            link.addEventListener('touchstart', this.#handleLinkClick.bind(this), {
                passive: true
            });
            link.addEventListener('click', this.#handleLinkClick.bind(this));
        });
    }
}
