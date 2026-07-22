use tauri::State;
use crate::{
    domain::settings::Settings,
    error::Result,
    state::AppState,
};

#[tauri::command]
pub async fn get_settings(state: State<'_, AppState>) -> Result<Settings> {
    Ok(state.config.read().await.data.settings.clone())
}

#[tauri::command]
pub async fn update_settings(
    settings: Settings,
    state: State<'_, AppState>,
) -> Result<Settings> {
    let mut config = state.config.write().await;
    config.data.settings = settings.clone();
    config.save()?;
    Ok(settings)
}
