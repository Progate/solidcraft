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
