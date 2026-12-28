//! SolidCraft's GPU work on top of the shared viewport renderer (`solidcraft_viewport_gpu`): the
//! path tracer ([`path`]) and SolidCraft's GPU environment ([`env`]), which the app reads and passes
//! to the viewport's GPU code.
#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, clippy::unimplemented, clippy::todo, clippy::unreachable)]
#![forbid(unsafe_code)]
// Display only: drawing, colour and interaction maths that never reaches a design, so the
// platform's libm is fine here (the workspace bans it elsewhere, #13866).
#![allow(clippy::disallowed_methods)]

#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
pub mod env;
#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
pub mod path;

#[cfg(not(all(target_arch = "wasm32", target_os = "unknown")))]
pub mod wavefront;

#[cfg(test)]
mod tests;
