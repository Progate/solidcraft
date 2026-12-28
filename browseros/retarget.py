#!/usr/bin/env python3
"""上流の「wasm32 = ブラウザーのページ」という分岐から、BrowserOS（wasm32 の Linux）を外す。

BrowserOS のプログラムには本物のファイル・スレッド・時計があり、wasm-bindgen は無いので、デスクトップの Linux の側を通す。
上流の版を上げるたびに掛け直せるよう、置き換えをここに置く。2 回掛けても結果は変わらない。
"""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = 'all(target_arch = "wasm32", target_os = "unknown")'
ARCH = re.compile(r'target_(?:arch\s*=\s*"wasm32"|family\s*=\s*"wasm")')

changed = 0
for name in subprocess.check_output(["git", "ls-files", "*.rs", "*Cargo.toml"], cwd=ROOT, text=True).splitlines():
    path = ROOT / name
    if not path.exists():
        continue
    text = path.read_text(encoding="utf-8")
    kept = text.replace(PAGE, "\0")
    new = ARCH.sub(lambda _: PAGE, kept).replace("\0", PAGE)
    if new != text:
        path.write_text(new, encoding="utf-8")
        changed += 1
print(f"{changed} files")
