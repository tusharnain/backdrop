use async_trait::async_trait;
use crate::error::Result;

#[async_trait]
pub trait WallpaperSetter: Send + Sync {
    async fn set(&self, path: &str) -> Result<()>;
}
