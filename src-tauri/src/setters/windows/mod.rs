use async_trait::async_trait;
use crate::error::{BackdropError, Result};
use super::traits::WallpaperSetter;

pub struct WindowsSetter;

#[async_trait]
impl WallpaperSetter for WindowsSetter {
    async fn set(&self, path: &str) -> Result<()> {
        use windows::Win32::UI::WindowsAndMessaging::{
            SystemParametersInfoW, SPIF_SENDCHANGE, SPIF_UPDATEINIFILE, SPI_SETDESKWALLPAPER,
        };

        let wide: Vec<u16> = path.encode_utf16().chain(std::iter::once(0)).collect();

        unsafe {
            SystemParametersInfoW(
                SPI_SETDESKWALLPAPER,
                0,
                Some(wide.as_ptr() as *mut _),
                SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
            )
            .map_err(|e| BackdropError::Setter(format!("SystemParametersInfoW: {}", e)))?;
        }

        Ok(())
    }
}
