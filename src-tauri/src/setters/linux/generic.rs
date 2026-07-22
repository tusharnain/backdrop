use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::super::traits::WallpaperSetter;

pub struct FehSetter;

#[async_trait]
impl WallpaperSetter for FehSetter {
    async fn set(&self, path: &str) -> Result<()> {
        let ok = tokio::process::Command::new("feh")
            .args(["--bg-fill", path])
            .status()
            .await
            .map(|s| s.success())
            .unwrap_or(false);

        if ok { return Ok(()); }

        let ok2 = tokio::process::Command::new("xwallpaper")
            .args(["--zoom", path])
            .status()
            .await
            .map(|s| s.success())
            .unwrap_or(false);

        if !ok2 {
            return Err(BackdropError::Setter(
                "No wallpaper tool found. Install feh: sudo apt install feh".into(),
            ));
        }

        Ok(())
    }
}
