## KUMANOPAN - Sample Site

静的サイト制作のスキルデモ用に作成した、架空のベーカリー「KUMANOPAN」のワンページサイトです。デザイン再現・アニメーション・アクセシビリティ・パフォーマンス最適化・軽量なインタラクション実装までを、プレーンな HTML/CSS(SCSS)/JavaScript でまとめています。

### デモ/スクリーンショット

- ローカルでそのまま `index.html` を開いて確認できます。
- 画像やフォントは同梱、ネットワークはライブラリ読み込みのみ（`scripts/vendors`）。ただし Googleマップの埋め込み（iframe）は外部（google.com）から読み込みます。

### 主要機能

- ヒーロースライダーとテキストの逐次アニメーション
  - `IntersectionObserver` ベースの `ScrollObserver` により入れ替わり制御
  - 文字分割 + GSAP によるふわっと出るモーション（`TweenTextAnimation`）
- スクロールに応じた段階的アピア（フェード/リフト）
- モバイルメニュー（タッチ/クリック両対応）
- 営業日カレンダー（純 JS で月送り・当日ハイライト）
- ページトップボタンの表示/非表示制御
- 画像の `loading="lazy"` と `srcset`、`<picture>` でレスポンシブ最適化

### 実装ハイライト（採用担当者向け）

- アニメーション基盤
  - `scripts/libs/scroll.js`: `IntersectionObserver` ラッパで一度のみ/複数回の発火を制御
  - `scripts/libs/text-animation.js`: テキストノードを走査し安全に分割 → GSAP で最適化設定（will-change 管理）
  - `scripts/main.js`: 観測対象の束ねとヘッダー/トップボタンの状態管理
- モバイルメニュー
  - `scripts/libs/mobile-menu.js`: ボタンとメニュー内のリンクは `click` だけで動かし、タッチ・マウス・キーボードのどれでも1回だけ発火する。開閉は `#global-container` のクラス切替と、ボタンの `aria-expanded` の更新のみでシンプル化
- カレンダー
  - `scripts/libs/calendar.js`: 依存なしで月送り・本日強調。月曜始まりに調整
- パフォーマンス
  - 重要画像の `preload`、`lazy`、スマホ/PC 切替の `<source media>`
  - ページ初期ローディングに `pace.js` を使用し UX を担保
- アクセシビリティ/SEO
  - `alt`/`aria-*`/`title` を各所に付与、ランドマークナビゲーション
  - `meta`/OG/Twitter Card、`application/ld+json` で `@type: Bakery` の構造化データ

### 技術スタック

- HTML5（セマンティクス/OGP/構造化データ）
- SCSS（`styles/style.scss` → `style.css`、コンポーネント分割）
- Vanilla JavaScript（ES2022 クラス、プライベートメソッド）
- GSAP（`scripts/vendors/gsap.min.js`）
- Pace.js（ローディング UI）

### ディレクトリ構成（抜粋）

```
./
├─ index.html
├─ styles/
│  ├─ style.scss, style.css, loader.css
│  └─ parts/, pages/, globals/
├─ scripts/
│  ├─ main.js
│  ├─ libs/
│  │  ├─ scroll.js
│  │  ├─ text-animation.js
│  │  ├─ mobile-menu.js
│  │  └─ calendar.js
│  └─ vendors/
│     ├─ gsap.min.js
│     └─ pace.js
├─ images/
└─ fonts/
```

### ローカルでの確認方法

- そのままブラウザで `index.html` を開く
  - Windows: `index.html` をダブルクリック
- もしくは簡易サーバを利用（相対パス/キャッシュ検証に便利）
  - Node.js がある場合: `npx serve .`（または VS Code の Live Server）

### 開発メモ

- SCSS はコンパイル済みの `style.css` を同梱。必要に応じて任意の SASS ツールで再ビルドしてください
- SCSS のコンパイル(Dart Sass 1.83.4、expanded 形式、.map あり): `npx sass@1.83.4 --style=expanded styles/style.scss:styles/style.css styles/loader.scss:styles/loader.css`
- ベンダーライブラリはすべて同梱（CDN 依存なし）。Googleマップの埋め込みだけは外部から読み込む

### コード整形

- Prettier 3.10.1 を使います（package.json は作らず、`npx` で版を固定して実行）
- 設定は `.prettierrc`、対象外のファイルは `.prettierignore` に書いています
- 整形: `npx prettier@3.10.1 --write .`
- 確認だけ: `npx prettier@3.10.1 --check .`

### Web フォントのサブセット

- 和文(`fonts/NotoSansJP-*.woff2`、`fonts/NotoSerifJP-*.woff2`)は、サイトで使う文字だけに絞ったサブセットです。本文・JS の文字列・CSS の `content` を変えたら作り直してください
- 和文に入れる文字は「使っている文字 + ひらがな・カタカナ全部 + 全角の記号 + ASCII」です
- Lato(`fonts/Lato-*.woff2`)はサブセット化せず、元の ttf を WOFF2 に圧縮しただけです。OFL の予約フォント名 "Lato" があり、OFL-FAQ 2.2 では WOFF/WOFF2 への圧縮だけなら改変にあたらないためです
- ライセンス(OFL)の扱い: Noto Sans JP と Noto Serif JP は使っている文字だけに絞ったサブセット(OFL でいう改変版)です。フォントの名前は元のままで、予約フォント名 "Source" は名前に含まれません。著作権と商標の表示は残しています。Lato は元のフォントを WOFF2 に圧縮しただけのものです
- 必要なもの: Python 3 と `pip install fonttools==4.56.0 brotli==1.1.0`
- 作り直す: `python tools/fonts.py build`
- 確かめる: `python tools/fonts.py check`(和文に足りない文字がないか、Lato が元の ttf と同じか。使っている文字の一覧は `python tools/fonts.py chars`)
- 元の ttf は git の管理から外しています。`fonts-src/` に置けばそれを使い、なければスクリプトが git の履歴から取り出します

### 画像の WebP / AVIF

- `images/` の `.webp` と `.avif` は、元の jpg / png から作ったものです(元の jpg / png は、WebP / AVIF を読めないブラウザ向けに残しています)
- 写真は表示の大きさに合わせた幅の版も作り、`srcset` の `w` と `sizes` で出し分けています
- 画質: WebP は quality 80、AVIF は quality 70(元の画像と並べて見比べて決めた値)
- 必要なもの: Python 3 と `pip install pillow==11.3.0`
- 作り直す: `python tools/images.py build`(作るファイルの一覧は `python tools/images.py list`)
- 幅を足したり変えたりしたら、`tools/images.py` と `index.html` の `srcset` の両方を直してください

### 評価ポイントの目安

- マークアップ: セマンティクス/アクセシビリティ属性/読み上げ考慮
- モーション: スクロール検知・逐次アニメ・UX を阻害しない軽量実装
- パフォーマンス: 画像最適化、`preload`/`lazy`、無駄な reflow/rerender 抑制
- 保守性: 機能別に小さなクラスへ分割し依存最小化

### ライセンス

このリポジトリは個人ポートフォリオ用途のサンプルです。商用利用や再配布を行う場合は、画像・フォントのライセンスにご注意ください。
