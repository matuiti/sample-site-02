## KUMANOPAN - Sample Site

架空のベーカリー「KUMANOPAN」のワンページサイトです。依頼の内容を自分で設定し、デザインからコーディング、公開までを1人で行いました。HTML・CSS(SCSS)・JavaScriptで、フレームワークを使わずに作っています。

- 公開しているサイト:https://sample-site-02.vercel.app/
- 制作:2024年7月〜11月。2026年11月に、アクセシビリティ・フォント・画像を見直す改修をしました

### 制作の分担

- 本人:依頼の内容の設定、デザイン(Figmaでワイヤーフレームとデザインカンプ)、コーディング、公開
- misa(Webデザイナー、https://lit.link/misa123illustdesign):写真とロゴの提供
- 2024年の制作では、生成AIは使っていません。2026年の改修では、生成AIを使いました

### 主な機能

- ヒーローのスライダーと、見出しの文字が1文字ずつ現れるアニメーション
  - `IntersectionObserver` をまとめた `ScrollObserver` で、画面に入ったときに切り替える
  - 文字を分割し、GSAPで動かす(`TweenTextAnimation`)
- スクロールに合わせて、要素がフェードしながら現れる
- スマートフォン用のメニュー
- 営業日のカレンダー(ライブラリを使わずに、月の切り替えと今日の強調を実装)
- ページの先頭に戻るボタンの表示の切り替え

### 実装の要点

- アニメーション
  - `scripts/libs/scroll.js`:`IntersectionObserver` を包み、1回だけ動かすか、何度も動かすかを選べるようにした
  - `scripts/libs/text-animation.js`:テキストのノードをたどって文字を分割し、GSAPで動かす(`will-change` は動いている間だけ付ける)
  - `scripts/main.js`:監視する要素をまとめ、ヘッダーとトップに戻るボタンの状態を管理する
- スマートフォン用のメニュー
  - `scripts/libs/mobile-menu.js`:ボタンとメニュー内のリンクは `click` だけで動かし、タッチ・マウス・キーボードのどれでも1回だけ動く。開閉は `#global-container` のクラスの切り替えと、ボタンの `aria-expanded` の更新で行う
- カレンダー
  - `scripts/libs/calendar.js`:ライブラリを使わずに、月の切り替えと今日の強調を実装。月曜始まり
- アクセシビリティ(2026年の改修で見直したもの)
  - 見出しの構造(`h1` を1つに)、`alt` の見直し、SVGの `id` の重複の解消
  - メニューの `aria-expanded` と `inert`、`:focus-visible` でのフォーカスの表示
  - 文字と背景の色の見直し、`prefers-reduced-motion` で動きを止める設定
- 画像とフォント
  - 写真はAVIF / WebPの版を作り、`<picture>`・`srcset`・`sizes` で表示の大きさに合わせて出し分ける。最初に見える画像だけ `preload` し、ほかは `loading="lazy"`
  - 和文フォントは、サイトで使う文字だけに絞ったサブセットにした
- SEO
  - `meta`・OGP・Twitter Card、`application/ld+json` で `@type: Bakery` の構造化データ
  - サンプルのため、`noindex` で検索エンジンに載らないようにしています

### 技術

- HTML
- SCSS(`styles/style.scss` → `style.css`、部品ごとに分割)
- JavaScript(ES2022のクラス、プライベートメソッド)
- GSAP(`scripts/vendors/gsap.min.js`)
- Pace.js(読み込み中のローディング表示)

### ディレクトリ構成(抜粋)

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
├─ fonts/
└─ tools/(フォントと画像を作り直すスクリプト)
```

### ローカルでの確認方法

- そのままブラウザで `index.html` を開く
- 簡易サーバーを使う場合:`npx serve .`(または VS Code の Live Server)
- 画像・フォント・ライブラリはすべて同梱しています。Googleマップの埋め込み(iframe)だけは外部から読み込みます

### 開発メモ

- SCSS はコンパイル済みの `style.css` を同梱。必要に応じて任意の SASS ツールで再ビルドしてください
- SCSS のコンパイル(Dart Sass 1.83.4、expanded 形式、.map あり): `npx sass@1.83.4 --style=expanded styles/style.scss:styles/style.css styles/loader.scss:styles/loader.css`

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

### 写真・ロゴ・フォントについて

- 写真とロゴは、misaから提供を受けたものです。このサイトの外での利用はご遠慮ください
- フォントは、それぞれのライセンス(OFL)に従って同梱しています
