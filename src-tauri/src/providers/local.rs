use std::path::Path;
use async_trait::async_trait;
use rand::seq::IteratorRandom;
use crate::{
    domain::wallpaper::Wallpaper,
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};
use super::traits::Provider;

static IMAGE_EXTS: &[&str] = &["jpg", "jpeg", "png", "webp", "bmp", "tiff"];

pub struct LocalProvider {
    id: String,
    _name: String,
    folder: String,
}

impl LocalProvider {
    pub fn new(id: String, name: String, folder: String) -> Self {
        Self { id, _name: name, folder }
    }
}

#[async_trait]
impl Provider for LocalProvider {
    fn id(&self) -> &str { &self.id }
    fn name(&self) -> &str { "Local" }

    async fn next(&self, _paths: &AppPaths) -> Result<Wallpaper> {
        let dir = Path::new(&self.folder);
        if !dir.exists() {
            return Err(BackdropError::NotFound(format!(
                "Folder not found: {}",
                self.folder
            )));
        }

        let entries: Vec<_> = std::fs::read_dir(dir)?
            .filter_map(|e| e.ok())
            .filter(|e| {
                e.path()
                    .extension()
                    .and_then(|x| x.to_str())
                    .map(|ext| IMAGE_EXTS.contains(&ext.to_lowercase().as_str()))
                    .unwrap_or(false)
            })
            .collect();

        let entry = entries
            .iter()
            .choose(&mut rand::thread_rng())
            .ok_or_else(|| BackdropError::NotFound(format!("No images in: {}", self.folder)))?;

        Ok(Wallpaper::new(
            entry.path().to_string_lossy().to_string(),
            &self.id,
        ))
    }
}
