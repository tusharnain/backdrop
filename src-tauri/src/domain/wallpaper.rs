use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};
use uuid::Uuid;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Wallpaper {
    pub id: Uuid,
    pub path: String,
    pub source_id: String,
    pub title: Option<String>,
    pub description: Option<String>,
    pub author: Option<String>,
    pub source_url: Option<String>,
    pub is_favorite: bool,
    pub applied_at: DateTime<Utc>,
}

impl Wallpaper {
    pub fn new(path: impl Into<String>, source_id: impl Into<String>) -> Self {
        Self {
            id: Uuid::new_v4(),
            path: path.into(),
            source_id: source_id.into(),
            title: None,
            description: None,
            author: None,
            source_url: None,
            is_favorite: false,
            applied_at: Utc::now(),
        }
    }
}
