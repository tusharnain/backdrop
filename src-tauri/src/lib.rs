mod commands;
mod domain;
mod error;
mod providers;
mod scheduler;
mod setters;
mod state;
mod storage;

use state::AppState;
use tauri::Manager;

pub fn run() {
    tracing_subscriber::fmt()
        .with_env_filter(
            tracing_subscriber::EnvFilter::try_from_default_env()
                .unwrap_or_else(|_| "backdrop=info".into()),
        )
        .init();

    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let state = AppState::new(app.handle())?;

            // Auto-start rotation if schedule is enabled.
            let schedule = state.config.blocking_read().data.schedule.clone();
            if schedule.enabled {
                let mut rotator = state.rotator.blocking_write();
                rotator.start(app.handle().clone(), schedule.interval_minutes);
            }

            app.manage(state);
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::wallpaper::get_current_wallpaper,
            commands::wallpaper::set_wallpaper,
            commands::wallpaper::next_wallpaper,
            commands::wallpaper::get_history,
            commands::wallpaper::toggle_favorite,
            commands::sources::get_sources,
            commands::sources::add_local_source,
            commands::sources::add_online_source,
            commands::sources::remove_source,
            commands::sources::toggle_source,
            commands::schedule::get_schedule,
            commands::schedule::update_schedule,
            commands::schedule::pause_scheduler,
            commands::schedule::resume_scheduler,
            commands::settings::get_settings,
            commands::settings::update_settings,
        ])
        .run(tauri::generate_context!())
        .expect("error while running Backdrop");
}
