class MobileMenu {
    constructor() {
        this.DOM = {};
        this.DOM.btn = document.querySelector('.mobile-menu__btn');
        this.DOM.links = document.querySelectorAll('.mobile-menu__link');
        this.DOM.container = document.querySelector('#global-container');
        this.DOM.menu = document.querySelector('#mobile-menu');
        // 閉じているメニューの中には Tab でたどり着けないようにする(開いたら外す)
        this.DOM.menu.inert = true;
        this.#addEvent();
    }

    #toggle() {
        const isOpen = this.DOM.container.classList.toggle('menu-open');
        // 開閉の状態を支援技術に伝える
        this.DOM.btn.setAttribute('aria-expanded', String(isOpen));
        this.DOM.menu.inert = !isOpen;
    }

    #handleLinkClick(e) {
        // メニューを閉じる
        this.#toggle();
        // リンク先に遷移させる
        const href = e.currentTarget.getAttribute('href');
        window.location.href = href;
    }

    #addEvent() {
        // タッチ・マウス・キーボード・支援技術のどれで操作しても click が1回だけ発生するので、
        // click だけを使う(touchstart も使うと二重に発火したり、キーボードで開けなくなったりする)
        this.DOM.btn.addEventListener('click', this.#toggle.bind(this));

        this.DOM.links.forEach(link => {
            link.addEventListener('click', this.#handleLinkClick.bind(this));
        });
    }
}
