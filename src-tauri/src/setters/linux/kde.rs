use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::super::traits::WallpaperSetter;

pub struct KdeSetter;

const PLASMA_SCRIPT: &str = r#"
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file://IMAGE_PATH");
}
"#;

#[async_trait]
impl WallpaperSetter for KdeSetter {
    async fn set(&self, path: &str) -> Result<()> {
        let script = PLASMA_SCRIPT.replace("IMAGE_PATH", path);
        let status = tokio::process::Command::new("qdbus")
            .args([
                "org.kde.plasmashell",
                "/PlasmaShell",
                "org.kde.PlasmaShell.evaluateScript",
                &script,
            ])
            .status()
            .await
            .map_err(|e| BackdropError::Setter(e.to_string()))?;

        if status.success() {
            return Ok(());
        }

        // Fallback: plasma-apply-wallpaperimage (KDE Plasma 5.27+)
        let status2 = tokio::process::Command::new("plasma-apply-wallpaperimage")
            .arg(path)
            .status()
            .await
            .map_err(|e| BackdropError::Setter(e.to_string()))?;

        if !status2.success() {
            return Err(BackdropError::Setter("KDE wallpaper setter failed".into()));
        }

        Ok(())
    }
}
