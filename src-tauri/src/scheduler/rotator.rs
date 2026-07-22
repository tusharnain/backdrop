use tokio::{task::JoinHandle, time};
use tauri::{AppHandle, Manager};
use crate::{
    providers::ProviderRegistry,
    setters,
    state::AppState,
};

pub struct Rotator {
    handle: Option<JoinHandle<()>>,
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

    /// Starts the background rotation loop, cancelling any previous one.
    pub fn start(&mut self, app: AppHandle, interval_mins: u32) {
        if let Some(h) = self.handle.take() {
            h.abort();
        }

        let handle = tokio::spawn(async move {
            let mut ticker =
                time::interval(time::Duration::from_secs(interval_mins as u64 * 60));
            ticker.tick().await; // skip the immediate first tick

            loop {
                ticker.tick().await;

                let state = app.state::<AppState>();

                {
                    let rotator = state.rotator.read().await;
                    if rotator.is_paused() { continue; }
                }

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
                            tracing::error!("wallpaper set: {e}");
                            continue;
                        }
                        state.rotator.write().await.set_current(wallpaper.clone());
                        let _ = state.history.write().await.insert(&wallpaper);
                    }
                    Err(e) => tracing::error!("provider error: {e}"),
                }
            }
        });

        self.handle = Some(handle);
    }

    pub fn stop(&mut self) {
        if let Some(h) = self.handle.take() {
            h.abort();
        }
    }
}
