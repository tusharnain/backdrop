pub mod generic;
pub mod gnome;
pub mod kde;
pub mod sway;
pub mod xfce;

use std::sync::Arc;
use crate::error::{BackdropError, Result};
use super::traits::WallpaperSetter;

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum DesktopEnv {
    Gnome,
    Kde,
    Xfce,
    Sway,
    I3,
    Generic,
}

pub fn detect_env() -> DesktopEnv {
    let xdg = std::env::var("XDG_CURRENT_DESKTOP")
        .unwrap_or_default()
        .to_lowercase();
    let session = std::env::var("DESKTOP_SESSION")
        .unwrap_or_default()
        .to_lowercase();
    let gnome_id = std::env::var("GNOME_DESKTOP_SESSION_ID").unwrap_or_default();
    let wayland = std::env::var("WAYLAND_DISPLAY").is_ok();

    if !gnome_id.is_empty() || xdg.contains("gnome") || session.contains("gnome") {
        return DesktopEnv::Gnome;
    }
    if xdg.contains("kde") || xdg.contains("plasma") || session.contains("plasma") {
        return DesktopEnv::Kde;
    }
    if xdg.contains("xfce") || session.contains("xfce") {
        return DesktopEnv::Xfce;
    }
    if wayland && std::env::var("SWAYSOCK").is_ok() {
        return DesktopEnv::Sway;
    }
    if std::env::var("I3SOCK").is_ok() {
        return DesktopEnv::I3;
    }
    DesktopEnv::Generic
}

pub fn detect_setter() -> Result<Arc<dyn WallpaperSetter>> {
    match detect_env() {
        DesktopEnv::Gnome => Ok(Arc::new(gnome::GnomeSetter)),
        DesktopEnv::Kde => Ok(Arc::new(kde::KdeSetter)),
        DesktopEnv::Xfce => Ok(Arc::new(xfce::XfceSetter)),
        DesktopEnv::Sway => Ok(Arc::new(sway::SwaySetter)),
        DesktopEnv::I3 | DesktopEnv::Generic => Ok(Arc::new(generic::FehSetter)),
    }
}
