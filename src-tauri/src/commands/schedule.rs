use tauri::{AppHandle, State};
use crate::{
    domain::schedule::Schedule,
    error::Result,
    state::AppState,
};

#[tauri::command]
pub async fn get_schedule(state: State<'_, AppState>) -> Result<Schedule> {
    Ok(state.config.read().await.data.schedule.clone())
}

#[tauri::command]
pub async fn update_schedule(
    schedule: Schedule,
    app: AppHandle,
    state: State<'_, AppState>,
) -> Result<Schedule> {
    let mut config = state.config.write().await;
    config.data.schedule = schedule.clone();
    config.save()?;
    drop(config);

    // Restart the rotator with the new interval if enabled.
    let mut rotator = state.rotator.write().await;
    if schedule.enabled {
        rotator.start(app, schedule.interval_minutes);
    } else {
        rotator.stop();
    }

    Ok(schedule)
}

#[tauri::command]
pub async fn pause_scheduler(state: State<'_, AppState>) -> Result<()> {
    state.rotator.write().await.pause();
    Ok(())
}

#[tauri::command]
pub async fn resume_scheduler(state: State<'_, AppState>) -> Result<()> {
    state.rotator.write().await.resume();
    Ok(())
}
