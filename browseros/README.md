# BrowserOS 向けの変更

SolidCraft v0.75.0 を BrowserOS のプログラム（`wasm32-browseros-linux-musl`。wasm32 の Linux）として組むための変更。

- **wasm32 を「ブラウザーのページ」と決め打ちしない**: `cfg(target_arch = "wasm32")` を `target_os = "unknown"` に絞り、BrowserOS では
  デスクトップの Linux の側（本物のファイル・スレッド・時計）を通す。機械的な置き換えで、`browseros/retarget.py` を掛け直せる
- **窓と GPU の部品を外す**: `solidcraft-window-gpu` の winit・egui-winit と、`solidcraft-gpu`・`solidcraft-viewport-gpu` の wgpu の
  backend は wasm32 では引かない。窓は BrowserOS の windowserver、3D のビューは Progate/packages の browser-solid が CPU で描く
- **vendor に足したもの**: どれも同じ理由の `cfg` の変更だけ
  - `vendor/wgpu`: `Cargo.toml` が指していた gfx-rs/wgpu の `b658cd09` から、使う crate だけを写した
  - `vendor/sysinfo` 0.40.1: wasm32 の Linux でも libc を引く
  - `vendor/rquickjs-sys` 0.15.0: スタックの位置を取れないところは wasi と同じ扱いにし、bindings も wasi のもの（同じ 32bit）を使う

## 名前・ロゴ・アイコン

SolidCraft のコードは MIT / Apache-2.0 だが、名前・ロゴ・アプリのアイコン・操作アイコンの絵の一部は
[LICENSE-BRAND](../LICENSE-BRAND) の対象で、改変したビルドをその名前と絵で配るには書面の許可が要る。そのため、ここでは
**Progate 3D CAD** という別の名前と絵にしている。

- **名前**: `rebrand.py` が、画面に出る文字列と翻訳だけを替える。コメント・識別子・保存形式の `solidcraft/N`・著作権表示は上流のまま
- **ロゴとアプリのアイコン**: 六角ナットの絵にした（`crates/look/src/glyphs.rs`・`crates/viewport/src/app_icon.rs`）。上流の
  `assets/branding`・`assets/icons/app`・`assets/icons/documents` は外したので、このブランチでは `apps/solidcraft`（デスクトップ版）は組めない
- **操作アイコン**: 次の 3 通り。1 枚ごとの出どころは [ATTRIBUTION.md](../ATTRIBUTION.md) にある
  - 上流で今も MIT / Apache-2.0 のものは、そのまま使う
  - LICENSE-BRAND が入る直前の上流のコミット `a34756830185` に MIT / Apache-2.0 で入っていたものは、その版の絵を使う
  - どちらにも無いものは `icons.py` が描く。溶接の 110 個（`weld-icons.txt`）は共通の 1 枚にしている
- **外した項目**: 寄付・Discord・マニュアル・更新の確認・不具合の報告・AI の接続。どれも上流の窓口へ飛ぶ

上流の版を上げるときは、`retarget.py`・`rebrand.py`・`icons.py` を掛け直し、上流に増えたアイコンのライセンスを ATTRIBUTION.md で確かめる。
