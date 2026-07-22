use tokio::time;
use tauri::{AppHandle, Manager, async_runtime};
use crate::{
    providers::ProviderRegistry,
    setters,
    state::AppState,
};

pub struct Rotator {
    handle: Option<async_runtime::JoinHandle<()>>,
    paused: bool,
    current: Option<crate::domain::wallpaper::Wallpaper>,
}

impl Rotator {
    pub fn new() -> Self {
        Self { handle: None, paused: false, current: None }
    }

    pub fn current(&self) -> Option<&crate::domain::wallpaper::Wallpaper> {
        self.current.as_ref()
    }

    pub fn set_current(&mut self, w: crate::domain::wallpaper::Wallpaper) {
        self.current = Some(w);
    }

    pub fn pause(&mut self)  { self.paused = true; }
    pub fn resume(&mut self) { self.paused = false; }
    pub fn is_paused(&self) -> bool { self.paused }

    pub fn start(&mut self, app: AppHandle, interval_mins: u32) {
        if let Some(h) = self.handle.take() { h.abort(); }

        let handle = async_runtime::spawn(async move {
            let mut ticker =
                time::interval(time::Duration::from_secs(interval_mins as u64 * 60));
            ticker.tick().await;

            loop {
                ticker.tick().await;

                let state = app.state::<AppState>();

                if state.rotator.read().await.is_paused() { continue; }

                let config = state.config.read().await;
                if !config.data.schedule.enabled { continue; }
                let registry = ProviderRegistry::build(&config.data.sources);
                drop(config);

                if registry.is_empty() { continue; }
                let Some(provider) = registry.pick_random() else { continue };

                match provider.next(&state.paths).await {
                    Ok(wallpaper) => {
                        let setter = match setters::detect() {
                            Ok(s) => s,
                            Err(e) => { tracing::error!("setter detect: {e}"); continue; }
                        };
                        if let Err(e) = setter.set(&wallpaper.path).await {
                            tracing::error!("set wallpaper: {e}"); continue;
                        }
                        state.rotator.write().await.set_current(wallpaper.clone());
                        let _ = state.history.lock().await.insert(&wallpaper);
                    }
                    Err(e) => tracing::error!("provider: {e}"),
                }
            }
        });

        self.handle = Some(handle);
    }

    pub fn stop(&mut self) {
        if let Some(h) = self.handle.take() { h.abort(); }
    }
}
