pub mod traits;

#[cfg(target_os = "linux")]
pub mod linux;

#[cfg(target_os = "windows")]
pub mod windows;

#[cfg(target_os = "macos")]
pub mod macos;

use std::sync::Arc;
use crate::error::{BackdropError, Result};
use traits::WallpaperSetter;

#[cfg(target_os = "linux")]
pub fn detect() -> Result<Arc<dyn WallpaperSetter>> {
    linux::detect_setter()
}

#[cfg(target_os = "windows")]
pub fn detect() -> Result<Arc<dyn WallpaperSetter>> {
    Ok(Arc::new(windows::WindowsSetter))
}

#[cfg(target_os = "macos")]
pub fn detect() -> Result<Arc<dyn WallpaperSetter>> {
    Ok(Arc::new(macos::MacOsSetter))
}

#[cfg(not(any(target_os = "linux", target_os = "windows", target_os = "macos")))]
pub fn detect() -> Result<Arc<dyn WallpaperSetter>> {
    Err(BackdropError::Setter("Unsupported platform".into()))
}
