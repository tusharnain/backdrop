use serde::{Deserialize, Serialize};
use crate::{
    domain::{schedule::Schedule, settings::Settings, source::Source},
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct AppConfig {
    pub sources: Vec<Source>,
    pub schedule: Schedule,
    pub settings: Settings,
}

pub struct ConfigStore {
    path: std::path::PathBuf,
    pub data: AppConfig,
}

impl ConfigStore {
    pub fn load(paths: &AppPaths) -> Result<Self> {
        let path = paths.config_file.clone();
        let data = if path.exists() {
            let raw = std::fs::read_to_string(&path)?;
            toml::from_str(&raw).map_err(|e| BackdropError::Config(e.to_string()))?
        } else {
            AppConfig::default()
        };
        Ok(Self { path, data })
    }

    pub fn save(&self) -> Result<()> {
        let raw = toml::to_string_pretty(&self.data)
            .map_err(|e| BackdropError::Config(e.to_string()))?;
        std::fs::write(&self.path, raw)?;
        Ok(())
    }
}
