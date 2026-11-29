"""画像の WebP / AVIF 版と、幅ごとの版を作るスクリプト。

使い方(リポジトリのルートで実行):
    python tools/images.py build   # images/ に .webp と .avif を作り直す
    python tools/images.py list    # 作るファイルの一覧と、元の画像を表示する(作らない)

必要なもの: Pillow 11.3.0 以上(AVIF に対応した版)
    pip install pillow==11.3.0

元の画像(jpg / png)はそのまま残す(WebP / AVIF を読めないブラウザ向け)。
画質の設定と、作る幅は下の定数で決める。幅を足したら index.html の srcset も直すこと。
"""

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "images"

# 画質(元の画像と並べて見比べて決めた値)
WEBP = {"quality": 80, "method": 6}
AVIF = {"quality": 70, "speed": 4}

# (元の画像, 出力の名前のもと, 作る幅のリスト)
#   幅のリストが None のものは、元と同じ大きさで作り、名前は元の名前のまま拡張子だけ変える
SOURCES = []
for n in ("01", "02", "03", "04"):
    # スマホ用のヒーロー(縦長)。元は 1534px 幅
    SOURCES.append((f"hero-{n}-sp@2x.jpg", f"hero-{n}-sp", [767, 1080, 1534]))
    # PC 用のヒーロー(横長)。About・ブログ・Instagram でも同じ写真を使う。元は 2732px 幅
    SOURCES.append((f"hero-{n}@2x.jpg", f"hero-{n}", [600, 1200, 1366, 2048, 2732]))
for name in ("access.jpg", "about-01.jpg", "bread-01.png", "bread-02.png", "bread-03.png",
             "bread-04.png", "bread-05.png", "bread-01@2x.png", "bread-03@2x.png"):
    SOURCES.append((name, Path(name).stem, None))


def outputs():
    """(元のパス, 幅 or None, 出力のパス(拡張子なし)) を返す。"""
    for src, stem, widths in SOURCES:
        if widths is None:
            yield IMG / src, None, IMG / stem
        else:
            for w in widths:
                yield IMG / src, w, IMG / f"{stem}-{w}"


def load(path, width):
    im = Image.open(path)
    im = im.convert("RGBA" if (im.mode in ("RGBA", "LA", "P") and ("transparency" in im.info or im.mode != "P")) else "RGB")
    if width and width != im.width:
        if width > im.width:
            raise ValueError(f"{path.name} は {im.width}px 幅なので、{width}px には拡大しない")
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def build():
    rows = []
    for src, width, out in outputs():
        im = load(src, width)
        for ext, opts, fmt in ((".avif", AVIF, "AVIF"), (".webp", WEBP, "WEBP")):
            dst = out.with_suffix(ext)
            im.save(dst, fmt, **opts)
            rows.append((dst.name, f"{im.width}x{im.height}", dst.stat().st_size, src.name))
    for name, size, nbytes, src in rows:
        print(f"{name:<26}{size:>11}{nbytes:>10,}  <- {src}")
    print(f"{len(rows)} files, {sum(r[2] for r in rows):,} bytes")


def show():
    for src, width, out in outputs():
        print(f"{src.name:<20} -> {out.name}.avif / .webp" + (f"  ({width}px 幅)" if width else ""))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "list":
        show()
    else:
        print(__doc__)
        sys.exit(2)
