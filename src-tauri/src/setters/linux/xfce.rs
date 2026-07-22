use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::super::traits::WallpaperSetter;

pub struct XfceSetter;

#[async_trait]
impl WallpaperSetter for XfceSetter {
    async fn set(&self, path: &str) -> Result<()> {
        let props = [
            "/backdrop/screen0/monitor0/workspace0/last-image",
            "/backdrop/screen0/monitoreDP-1/workspace0/last-image",
        ];

        let mut any_ok = false;
        for prop in props {
            let ok = tokio::process::Command::new("xfconf-query")
                .args(["--channel", "xfce4-desktop", "--property", prop, "--set", path])
                .status()
                .await
                .map(|s| s.success())
                .unwrap_or(false);

            if ok { any_ok = true; }
        }

        if !any_ok {
            return Err(BackdropError::Setter("xfconf-query failed for all known XFCE properties".into()));
        }

        Ok(())
    }
}
