use serde::{Deserialize, Serialize};
use uuid::Uuid;

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum SourceKind {
    Local,
    Bing,
    NasaApod,
    Unsplash,
    Reddit,
    Wikimedia,
}

impl std::fmt::Display for SourceKind {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Local => write!(f, "local"),
            Self::Bing => write!(f, "bing"),
            Self::NasaApod => write!(f, "nasa_apod"),
            Self::Unsplash => write!(f, "unsplash"),
            Self::Reddit => write!(f, "reddit"),
            Self::Wikimedia => write!(f, "wikimedia"),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Source {
    pub id: Uuid,
    pub kind: SourceKind,
    pub name: String,
    pub enabled: bool,
    /// Flexible per-source config: local → `{"path":"..."}`, reddit → `{"subreddit":"..."}`, etc.
    pub config: serde_json::Value,
}

impl Source {
    pub fn local(name: impl Into<String>, folder_path: impl Into<String>) -> Self {
        Self {
            id: Uuid::new_v4(),
            kind: SourceKind::Local,
            name: name.into(),
            enabled: true,
            config: serde_json::json!({ "path": folder_path.into() }),
        }
    }

    pub fn online(kind: SourceKind, name: impl Into<String>, config: serde_json::Value) -> Self {
        Self {
            id: Uuid::new_v4(),
            kind,
            name: name.into(),
            enabled: true,
            config,
        }
    }
}
