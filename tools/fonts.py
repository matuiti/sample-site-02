"""Web フォント(woff2)を作り直す・確かめるスクリプト。

- Noto Sans JP / Noto Serif JP: ページで使う文字に絞ったサブセットにする
- Lato: サブセット化せず、元の ttf を WOFF2 に圧縮するだけ(OFL の予約フォント名 "Lato" があり、
  OFL-FAQ 2.2 では WOFF/WOFF2 への圧縮だけなら改変にあたらないため)

使い方(リポジトリのルートで実行):
    python tools/fonts.py build   # 文字を集めて fonts/*.woff2 を作り直す
    python tools/fonts.py check   # 使っている文字が入っているか、Lato が元の ttf と同じかを確かめる
    python tools/fonts.py chars   # 集めた文字を表示する

必要なもの: fonttools と brotli(pip install fonttools==4.56.0 brotli==1.1.0)

元の ttf は git の管理から外してある。fonts-src/ に置けばそれを使い、
なければ SOURCE_REF のコミットから git で取り出して fonts-src/ に保存する。
"""

import html.parser
import re
import subprocess
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "fonts-src"
OUT_DIR = ROOT / "fonts"
# 元の ttf がまだ git の管理下にあった最後のコミット
SOURCE_REF = "253e3063b7b4e935893568604ebf71db4ed89066"

HTML_FILES = ["index.html"]
JS_FILES = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "scripts").glob("**/*.js")
                  if "vendors" not in p.parts)
CSS_FILES = ["styles/style.css", "styles/loader.css"]

# 表示されうる属性(alt は画像が読めないときに本文のフォントで出る)
TEXT_ATTRS = {"alt", "title", "aria-label", "placeholder", "value"}


def ranges(*pairs):
    return {c for a, b in pairs for c in range(a, b + 1)}


ASCII = ranges((0x20, 0x7E))
JA_EXTRA = (
    ASCII
    | ranges((0x3040, 0x309F))  # ひらがな
    | ranges((0x30A0, 0x30FF), (0x31F0, 0x31FF))  # カタカナ、カタカナ拡張
    | ranges((0x3000, 0x303F))  # CJK の記号と句読点(全角スペース、「」、、。など)
    | ranges((0xFF00, 0xFFEF))  # 全角英数・全角記号、半角カナ
    | {0xA0}  # text-animation.js が空白を &nbsp; に置き換えるため
)

# (元の ttf, 出力する woff2, 種類)
#   "ja":       サブセット化して WOFF2 にする
#   "compress": サブセット化せず、WOFF2 に圧縮するだけ(フォントのデータは変えない)
FONTS = [
    ("Lato-Regular.ttf", "Lato-Regular.woff2", "compress"),
    ("Lato-Italic.ttf", "Lato-Italic.woff2", "compress"),
    ("Lato-Bold.ttf", "Lato-Bold.woff2", "compress"),
    ("Lato-BoldItalic.ttf", "Lato-BoldItalic.woff2", "compress"),
    ("NotoSansJP-Medium.ttf", "NotoSansJP-Medium.woff2", "ja"),
    ("NotoSansJP-Bold.ttf", "NotoSansJP-Bold.woff2", "ja"),
    ("NotoSansJP-Black.ttf", "NotoSansJP-Black.woff2", "ja"),
    ("NotoSerifJP-Bold.ttf", "NotoSerifJP-Bold.woff2", "ja"),
]


# ---------------------------------------------------------------- 文字を集める

def js_strings(src):
    """JS のソースから文字列リテラルとテンプレートリテラルの中身を取り出す(コメントは除く)。"""
    out = []
    token = re.compile(r"""//[^\n]*|/\*.*?\*/|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`""", re.S)
    for m in token.finditer(src):
        t = m.group(0)
        if t.startswith(("//", "/*")):
            continue
        body = t[1:-1]
        if t[0] == "`":
            body = re.sub(r"\$\{[^}]*\}", "", body)
        out.append(body)
    return "".join(out)


def css_contents(src):
    """CSS の content プロパティの文字列を取り出す(\\XXXX のエスケープも戻す)。"""
    out = []
    for m in re.finditer(r"""content\s*:\s*([^;}]*)""", src):
        for s in re.finditer(r""""((?:\\.|[^"\\])*)"|'((?:\\.|[^'\\])*)'""", m.group(1)):
            body = s.group(1) if s.group(1) is not None else s.group(2)
            body = re.sub(r"\\([0-9a-fA-F]{1,6})\s?", lambda e: chr(int(e.group(1), 16)), body)
            out.append(re.sub(r"\\(.)", r"\1", body))
    return "".join(out)


class _HTMLText(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.scripts, self.styles = [], [], []
        self._in = None
        self._skip_script = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k, v in attrs:
            if k in TEXT_ATTRS and v:
                self.text.append(v)
        if tag in ("script", "style"):
            self._in = tag
            self._skip_script = tag == "script" and ("src" in a or a.get("type") == "application/ld+json")

    def handle_endtag(self, tag):
        if tag == self._in:
            self._in = None

    def handle_data(self, data):
        if self._in == "script":
            if not self._skip_script:
                self.scripts.append(data)
        elif self._in == "style":
            self.styles.append(data)
        else:
            self.text.append(data)


def collect_chars():
    """ページで表示されうる文字を、出どころ別に集める。"""
    found = {}

    def add(label, s):
        found.setdefault(label, set()).update(ord(c) for c in s if not c.isspace() or c in " \u3000\xa0")

    for f in HTML_FILES:
        p = _HTMLText()
        p.feed((ROOT / f).read_text(encoding="utf-8"))
        add(f"{f}(本文・属性)", "".join(p.text))
        add(f"{f}(インラインの JS の文字列)", js_strings("".join(p.scripts)))
        add(f"{f}(インラインの CSS の content)", css_contents("".join(p.styles)))
    for f in JS_FILES:
        add(f"{f}(文字列)", js_strings((ROOT / f).read_text(encoding="utf-8")))
    css_all = "".join(p.styles)
    for f in CSS_FILES:
        src = (ROOT / f).read_text(encoding="utf-8")
        css_all += src
        add(f"{f}(content)", css_contents(src))
    # 行の省略(line-clamp / text-overflow: ellipsis)では、ブラウザが「…」を描く。
    # フォントにないと「...」で代用され、見た目が変わる
    if re.search(r"line-clamp\s*:|text-overflow\s*:\s*ellipsis", css_all):
        add("CSS の行の省略(…)", "…")
    return found


def used_chars():
    return set().union(*collect_chars().values())


# ---------------------------------------------------------------- サブセット化

def source_path(name):
    p = SRC_DIR / name
    if not p.exists():
        SRC_DIR.mkdir(exist_ok=True)
        print(f"  fonts-src/{name} がないので git の {SOURCE_REF[:7]} から取り出します")
        data = subprocess.run(["git", "show", f"{SOURCE_REF}:fonts/{name}"], cwd=ROOT,
                              check=True, capture_output=True).stdout
        p.write_bytes(data)
    return p


def compress_only(src, out):
    """フォントのデータを変えずに WOFF2 に圧縮する(グリフ・名前・ヒンティング・OpenType の機能はそのまま)。"""
    font = TTFont(src, recalcBBoxes=False, recalcTimestamp=False)
    font.flavor = "woff2"
    font.save(out)
    return font


def build():
    used = used_chars()
    OUT_DIR.mkdir(exist_ok=True)
    rows = []
    for src_name, out_name, kind in FONTS:
        src = source_path(src_name)
        out = OUT_DIR / out_name
        if kind == "compress":
            font = compress_only(src, out)
            rows.append((src_name, src.stat().st_size, out_name, out.stat().st_size, len(font.getBestCmap())))
            continue
        unicodes = JA_EXTRA | used
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["*"]  # palt など、すべての OpenType 機能を残す
        opts.name_IDs = ["*"]  # 著作権・ライセンスの記述を残す
        opts.name_languages = ["*"]
        opts.notdef_outline = True
        opts.glyph_names = False
        font = subset.load_font(str(src), opts)
        s = subset.Subsetter(opts)
        s.populate(unicodes=unicodes)
        s.subset(font)
        subset.save_font(font, str(out), opts)
        rows.append((src_name, src.stat().st_size, out_name, out.stat().st_size, len(font.getBestCmap())))
    print(f"{'元の ttf':<26}{'元の大きさ':>14}  {'woff2':<26}{'大きさ':>10}  文字数")
    for a, sa, b, sb, n in rows:
        print(f"{a:<26}{sa:>14,}  {b:<26}{sb:>10,}  {n}")


# ---------------------------------------------------------------- 照合

def same_as_source(src, out):
    """WOFF2 を開き直して、元の ttf とフォントのデータが同じかを確かめる。違う項目のリストを返す。"""
    a, b = TTFont(src), TTFont(out)
    diffs = []
    if a.getGlyphOrder() != b.getGlyphOrder():
        diffs.append("glyph order")
    if sorted(a.keys()) != sorted(b.keys()):
        diffs.append(f"tables {sorted(set(a.keys()) ^ set(b.keys()))}")
    for tag in sorted(set(a.keys()) & set(b.keys()) - {"GlyphOrder"}):
        if tag == "loca":  # glyf から作られる位置の表なので、glyf の比較に含める
            continue
        if tag == "glyf":
            ga, gb = a["glyf"], b["glyf"]
            if any(ga[g].compile(ga) != gb[g].compile(gb) for g in a.getGlyphOrder()):
                diffs.append("glyf")
            continue
        if tag == "head":
            # checkSumAdjustment はファイル全体から計算する値なので除く。
            # flags の bit 11(0x0800)は、WOFF2 の仕様で圧縮のときに立てると決まっている印なので除く
            ha, hb = dict(vars(a["head"])), dict(vars(b["head"]))
            for h in (ha, hb):
                h.pop("checkSumAdjustment", None)
                h["flags"] &= ~0x0800
            if ha != hb:
                diffs.append("head")
            continue
        if a[tag].compile(a) != b[tag].compile(b):
            diffs.append(tag)
    return diffs


def check():
    used = used_chars()
    ok = True
    for src_name, out_name, kind in FONTS:
        if kind == "compress":
            diffs = same_as_source(source_path(src_name), OUT_DIR / out_name)
            n = len(TTFont(OUT_DIR / out_name).getGlyphOrder())
            result = "同じ" if not diffs else "違う: " + ", ".join(diffs)
            print(f"{out_name:<26} 元の ttf と同じか: {result}(グリフ {n})")
            ok &= not diffs
            continue
        sub = set(TTFont(OUT_DIR / out_name).getBestCmap())
        want = used
        missing = sorted(want - sub)
        status = "OK" if not missing else "足りない文字あり"
        print(f"{out_name:<26} 必要 {len(want):>4} 文字 / 入っている {len(want) - len(missing):>4} 文字  {status}")
        for c in missing:
            print(f"    U+{c:04X} {chr(c)!r}")
        ok &= not missing
    # どのフォントにも入っていない文字(元の ttf にもない文字は、整形前からほかのフォントで表示されている)
    all_sub = set().union(*(set(TTFont(OUT_DIR / o).getBestCmap()) for _, o, _ in FONTS))
    nowhere = sorted(used - all_sub)
    print(f"\nどのフォントにもない文字: {len(nowhere)}")
    for c in nowhere:
        print(f"    U+{c:04X} {chr(c)!r}")
    return ok and not nowhere


def show_chars():
    found = collect_chars()
    for label, cs in found.items():
        print(f"{label}: {len(cs)} 文字")
    allc = used_chars()
    print(f"合計: {len(allc)} 文字")
    print("".join(sorted(chr(c) for c in allc)))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "check":
        sys.exit(0 if check() else 1)
    elif cmd == "chars":
        show_chars()
    else:
        print(__doc__)
        sys.exit(2)
