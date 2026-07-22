use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Schedule {
    pub enabled: bool,
    pub interval_minutes: u32,
    pub shuffle: bool,
    pub pause_on_battery: bool,
    pub pause_on_fullscreen: bool,
}

impl Default for Schedule {
    fn default() -> Self {
        Self {
            enabled: true,
            interval_minutes: 30,
            shuffle: true,
            pause_on_battery: true,
            pause_on_fullscreen: false,
        }
    }
}
