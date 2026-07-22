use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::super::traits::WallpaperSetter;

pub struct GnomeSetter;

#[async_trait]
impl WallpaperSetter for GnomeSetter {
    async fn set(&self, path: &str) -> Result<()> {
        let uri = format!("file://{}", path);

        let status = tokio::process::Command::new("gsettings")
            .args(["set", "org.gnome.desktop.background", "picture-uri", &uri])
            .status()
            .await
            .map_err(|e| BackdropError::Setter(e.to_string()))?;

        if !status.success() {
            return Err(BackdropError::Setter("gsettings picture-uri failed".into()));
        }

        // Dark-mode variant — ignore errors.
        let _ = tokio::process::Command::new("gsettings")
            .args(["set", "org.gnome.desktop.background", "picture-uri-dark", &uri])
            .status()
            .await;

        Ok(())
    }
}
