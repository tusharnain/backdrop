use async_trait::async_trait;
use serde::Deserialize;
use crate::{
    domain::wallpaper::Wallpaper,
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};
use super::{cache, traits::Provider};

const UNSPLASH_API: &str = "https://api.unsplash.com/photos/random";

#[derive(Deserialize)]
struct UnsplashPhoto {
    id: String,
    description: Option<String>,
    alt_description: Option<String>,
    urls: UnsplashUrls,
    user: UnsplashUser,
    links: UnsplashLinks,
}

#[derive(Deserialize)]
struct UnsplashUrls { full: String }

#[derive(Deserialize)]
struct UnsplashUser { name: String }

#[derive(Deserialize)]
struct UnsplashLinks { html: String }

pub struct UnsplashProvider {
    id: String,
    query: String,
    access_key: Option<String>,
    client: reqwest::Client,
}

impl UnsplashProvider {
    pub fn new(id: String, query: String, access_key: Option<String>) -> Self {
        Self { id, query, access_key, client: reqwest::Client::new() }
    }
}

#[async_trait]
impl Provider for UnsplashProvider {
    fn id(&self) -> &str { &self.id }
    fn name(&self) -> &str { "Unsplash" }

    async fn next(&self, paths: &AppPaths) -> Result<Wallpaper> {
        let access_key = self
            .access_key
            .as_deref()
            .ok_or_else(|| BackdropError::Config("Unsplash access key not set".into()))?;

        let photo: UnsplashPhoto = self
            .client
            .get(UNSPLASH_API)
            .query(&[("query", self.query.as_str()), ("orientation", "landscape")])
            .header("Authorization", format!("Client-ID {}", access_key))
            .send()
            .await?
            .json()
            .await?;

        let dest = cache::download(&self.client, &photo.urls.full, "jpg", paths).await?;
        let title = photo
            .description
            .or(photo.alt_description)
            .unwrap_or_else(|| photo.id.clone());

        Ok(Wallpaper {
            path: dest.to_string_lossy().into(),
            source_id: self.id.clone(),
            title: Some(title),
            author: Some(photo.user.name),
            source_url: Some(photo.links.html),
            ..Wallpaper::new("", &self.id)
        })
    }
}
