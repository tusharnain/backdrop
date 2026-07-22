use std::sync::Arc;
use tokio::sync::{Mutex, RwLock};
use tauri::AppHandle;
use crate::{
    error::Result,
    scheduler::Rotator,
    storage::{config::ConfigStore, history::HistoryStore, paths::AppPaths},
};

pub struct AppState {
    pub paths: AppPaths,
    pub config: Arc<RwLock<ConfigStore>>,
    pub history: Arc<Mutex<HistoryStore>>,   // Mutex: rusqlite::Connection is Send but not Sync
    pub rotator: Arc<RwLock<Rotator>>,
}

impl AppState {
    pub fn new(app: &AppHandle) -> Result<Self> {
        let paths = AppPaths::new(app)?;
        let config = Arc::new(RwLock::new(ConfigStore::load(&paths)?));
        let history = Arc::new(Mutex::new(HistoryStore::open(&paths)?));
        let rotator = Arc::new(RwLock::new(Rotator::new()));
        Ok(Self { paths, config, history, rotator })
    }
}
