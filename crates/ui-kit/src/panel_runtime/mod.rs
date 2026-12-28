//! App-neutral panel placement runtime: layout fitting, drag-to-dock/undock/stack/tab
//! interaction, floating bounds, desktop pop-out windows (`Floating` fallback on `wasm32`;
//! `Rule::Capability` refusal when desktop `native_windows` is `false`), and persistence via
//! `PanelLayoutStore`.

mod drag_paint;
mod host;
mod interaction;
mod layout;
#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
mod native;
#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
mod native_ui;
mod runtime;
mod surfaces;
mod workspace;

#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
pub use drag_paint::WindowCard;
pub use host::*;
pub use interaction::*;
pub use layout::*;
#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
pub use native::{DesktopNativeAdapter, NativeMonitor};
#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
pub use native_ui::{
    WindowAction as NativeWindowAction, paint as paint_native_window, paint_drop as paint_native_drop, window_chrome as native_window_chrome,
};
pub use runtime::*;
pub use surfaces::*;
pub use workspace::*;
