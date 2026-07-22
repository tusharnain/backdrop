use std::path::PathBuf;
use tauri::{AppHandle, Manager};
use crate::error::{BackdropError, Result};

pub struct AppPaths {
    pub config_file: PathBuf,
    pub history_db: PathBuf,
    pub cache_dir: PathBuf,
}

impl AppPaths {
    pub fn new(app: &AppHandle) -> Result<Self> {
        let config_dir = app
            .path()
            .app_config_dir()
            .map_err(|e| BackdropError::Config(e.to_string()))?;
        let data_dir = app
            .path()
            .app_data_dir()
            .map_err(|e| BackdropError::Config(e.to_string()))?;
        let cache_dir = app
            .path()
            .app_cache_dir()
            .map_err(|e| BackdropError::Config(e.to_string()))?;

        std::fs::create_dir_all(&config_dir)?;
        std::fs::create_dir_all(&data_dir)?;
        std::fs::create_dir_all(&cache_dir)?;

        Ok(Self {
            config_file: config_dir.join("config.toml"),
            history_db: data_dir.join("history.db"),
            cache_dir,
        })
    }
}
