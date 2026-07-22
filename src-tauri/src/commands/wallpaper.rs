use tauri::State;
use crate::{
    domain::wallpaper::Wallpaper,
    error::Result,
    providers::ProviderRegistry,
    setters,
    state::AppState,
};

#[tauri::command]
pub async fn get_current_wallpaper(state: State<'_, AppState>) -> Result<Option<Wallpaper>> {
    let rotator = state.rotator.read().await;
    Ok(rotator.current().cloned())
}

#[tauri::command]
pub async fn set_wallpaper(path: String, state: State<'_, AppState>) -> Result<Wallpaper> {
    let setter = setters::detect()?;
    setter.set(&path).await?;

    let wallpaper = Wallpaper::new(path, "manual");
    state.history.write().await.insert(&wallpaper)?;
    state.rotator.write().await.set_current(wallpaper.clone());

    Ok(wallpaper)
}

#[tauri::command]
pub async fn next_wallpaper(state: State<'_, AppState>) -> Result<Wallpaper> {
    let config = state.config.read().await;
    let registry = ProviderRegistry::build(&config.data.sources);
    drop(config);

    let provider = registry
        .pick_random()
        .ok_or_else(|| crate::error::BackdropError::NotFound("No sources configured".into()))?;

    let wallpaper = provider.next(&state.paths).await?;

    let setter = setters::detect()?;
    setter.set(&wallpaper.path).await?;

    state.history.write().await.insert(&wallpaper)?;
    state.rotator.write().await.set_current(wallpaper.clone());

    Ok(wallpaper)
}

#[tauri::command]
pub async fn get_history(
    limit: Option<usize>,
    state: State<'_, AppState>,
) -> Result<Vec<Wallpaper>> {
    state.history.read().await.list(limit.unwrap_or(100))
}

#[tauri::command]
pub async fn toggle_favorite(
    id: String,
    is_favorite: bool,
    state: State<'_, AppState>,
) -> Result<()> {
    let uuid = uuid::Uuid::parse_str(&id)
        .map_err(|_| crate::error::BackdropError::NotFound(format!("Invalid UUID: {}", id)))?;
    state
        .history
        .write()
        .await
        .set_favorite(&uuid, is_favorite)
}
