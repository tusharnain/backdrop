use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::traits::WallpaperSetter;

pub struct MacOsSetter;

#[async_trait]
impl WallpaperSetter for MacOsSetter {
    async fn set(&self, path: &str) -> Result<()> {
        let script = format!(
            r#"tell application "Finder" to set desktop picture to POSIX file "{}""#,
            path.replace('"', "\\\"")
        );

        let status = tokio::process::Command::new("osascript")
            .args(["-e", &script])
            .status()
            .await
            .map_err(|e| BackdropError::Setter(e.to_string()))?;

        if !status.success() {
            return Err(BackdropError::Setter("osascript wallpaper set failed".into()));
        }

        Ok(())
    }
}
