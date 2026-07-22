use tauri::State;
use uuid::Uuid;
use crate::{
    domain::source::{Source, SourceKind},
    error::{BackdropError, Result},
    state::AppState,
};

#[tauri::command]
pub async fn get_sources(state: State<'_, AppState>) -> Result<Vec<Source>> {
    Ok(state.config.read().await.data.sources.clone())
}

#[tauri::command]
pub async fn add_local_source(
    name: String,
    path: String,
    state: State<'_, AppState>,
) -> Result<Source> {
    let source = Source::local(name, path);
    let mut config = state.config.write().await;
    config.data.sources.push(source.clone());
    config.save()?;
    Ok(source)
}

#[tauri::command]
pub async fn add_online_source(
    kind: SourceKind,
    name: String,
    config_json: serde_json::Value,
    state: State<'_, AppState>,
) -> Result<Source> {
    let source = Source::online(kind, name, config_json);
    let mut config = state.config.write().await;
    config.data.sources.push(source.clone());
    config.save()?;
    Ok(source)
}

#[tauri::command]
pub async fn remove_source(id: String, state: State<'_, AppState>) -> Result<()> {
    let uuid = Uuid::parse_str(&id)
        .map_err(|_| BackdropError::NotFound(format!("Invalid source id: {}", id)))?;
    let mut config = state.config.write().await;
    config.data.sources.retain(|s| s.id != uuid);
    config.save()
}

#[tauri::command]
pub async fn toggle_source(
    id: String,
    enabled: bool,
    state: State<'_, AppState>,
) -> Result<()> {
    let uuid = Uuid::parse_str(&id)
        .map_err(|_| BackdropError::NotFound(format!("Invalid source id: {}", id)))?;
    let mut config = state.config.write().await;
    if let Some(s) = config.data.sources.iter_mut().find(|s| s.id == uuid) {
        s.enabled = enabled;
    }
    config.save()
}
