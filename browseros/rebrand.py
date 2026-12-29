#!/usr/bin/env python3
"""配布するアプリの名前を、上流の「SolidCraft」から Progate の名前へ替える。

上流の名前・ロゴ・操作アイコンの絵は LICENSE-BRAND の対象で、改変したビルドを配るときには付けられない。
上流の版を上げるたびに掛け直せるよう、置き換えをここに置く。2 回掛けても結果は変わらない。

- 画面に出る文字列（Rust の文字列リテラルと assets/locales の翻訳）だけを替える。コメント・識別子・テストは上流のまま
- 上流を指す文（KEEP）と、保存したファイルや他のプログラムとの約束になっている文字列は替えない

`--list` を付けると、書き込まずに対象の行を出す。
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NEW = "Progate 3D CAD"
NAME = re.compile(r"(?:(?<![A-Za-z0-9_/.\-])|(?<=\\n))SolidCraft(?![A-Za-z0-9_/]|\.app|\.AppImage|-)")
TEST = re.compile(r"(^|/)(tests?|benches|examples)(/|\.rs$)|_tests?(/|\.rs$)|test_support")
# コメントと文字列を先頭から順に読む。文字列の中の // と、コメントの中の " を取り違えないため
TOKEN = re.compile(
    r'//[^\n]*|/\*.*?\*/|b?r(#*)".*?"\1|b?"(?:[^"\\]|\\.)*"|\'(?:[^\'\\\n]|\\[^\n]{1,10}?)\'',
    re.S,
)
KEEP = ("SolidCraft contributors", "Based on SolidCraft", "SolidCraft is licensed under", ".sym.gz")

listing = "--list" in sys.argv
changed = 0


def swap(text: str) -> str:
    return NAME.sub(NEW, text)


def rust(text: str, name: str) -> str:
    def token(m: re.Match) -> str:
        s = m[0]
        if s.startswith(("//", "/*", "'")) or any(k in s for k in KEEP):
            return s
        new = swap(s)
        if new != s and listing:
            print(f"{name}:{text.count(chr(10), 0, m.start()) + 1}: {' '.join(s.split())[:210]}")
        return new

    return TOKEN.sub(token, text)


files = subprocess.check_output(["git", "ls-files", "crates", "assets/locales"], cwd=ROOT, text=True).splitlines()
for name in files:
    if TEST.search(name) or not name.endswith((".rs", ".json")) or ("/src/" not in name and "locales/" not in name):
        continue
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    if name.endswith(".rs"):
        new = rust(text, name)
    else:
        new = "".join(l if any(k in l for k in KEEP) else swap(l) for l in text.splitlines(True))
    if new != text:
        changed += 1
        if not listing:
            path.write_text(new, encoding="utf-8")
print(f"{changed} files")
