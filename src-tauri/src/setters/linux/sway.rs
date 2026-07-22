use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::super::traits::WallpaperSetter;

pub struct SwaySetter;

#[async_trait]
impl WallpaperSetter for SwaySetter {
    async fn set(&self, path: &str) -> Result<()> {
        if cmd_exists("swww").await {
            let _ = tokio::process::Command::new("swww-daemon").spawn();
            tokio::time::sleep(std::time::Duration::from_millis(200)).await;

            let ok = tokio::process::Command::new("swww")
                .args(["img", path, "--transition-type", "fade"])
                .status()
                .await
                .map(|s| s.success())
                .unwrap_or(false);

            if ok { return Ok(()); }
        }

        let _ = tokio::process::Command::new("pkill").arg("swaybg").status().await;

        tokio::process::Command::new("swaybg")
            .args(["-i", path, "-m", "fill"])
            .spawn()
            .map_err(|e| BackdropError::Setter(format!("swaybg: {}", e)))?;

        Ok(())
    }
}

async fn cmd_exists(cmd: &str) -> bool {
    tokio::process::Command::new("which")
        .arg(cmd)
        .output()
        .await
        .map(|o| o.status.success())
        .unwrap_or(false)
}
