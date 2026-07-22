use async_trait::async_trait;
use crate::{domain::wallpaper::Wallpaper, error::Result, storage::paths::AppPaths};

#[async_trait]
pub trait Provider: Send + Sync {
    fn id(&self) -> &str;
    fn name(&self) -> &str;
    async fn next(&self, paths: &AppPaths) -> Result<Wallpaper>;
}
