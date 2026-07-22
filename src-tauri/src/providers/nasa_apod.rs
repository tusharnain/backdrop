use async_trait::async_trait;
use serde::Deserialize;
use crate::{
    domain::wallpaper::Wallpaper,
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};
use super::{cache, traits::Provider};

const NASA_API: &str = "https://api.nasa.gov/planetary/apod";

#[derive(Deserialize)]
struct ApodResponse {
    title: String,
    explanation: String,
    url: String,
    hdurl: Option<String>,
    copyright: Option<String>,
    media_type: String,
}

pub struct NasaApodProvider {
    id: String,
    api_key: String,
    client: reqwest::Client,
}

impl NasaApodProvider {
    pub fn new(id: String, api_key: Option<String>) -> Self {
        Self {
            id,
            api_key: api_key.unwrap_or_else(|| "DEMO_KEY".into()),
            client: reqwest::Client::new(),
        }
    }
}

#[async_trait]
impl Provider for NasaApodProvider {
    fn id(&self) -> &str { &self.id }
    fn name(&self) -> &str { "NASA APOD" }

    async fn next(&self, paths: &AppPaths) -> Result<Wallpaper> {
        let resp: ApodResponse = self
            .client
            .get(NASA_API)
            .query(&[("api_key", &self.api_key)])
            .send()
            .await?
            .json()
            .await?;

        if resp.media_type != "image" {
            return Err(BackdropError::Provider(
                "NASA APOD today is a video, not an image".into(),
            ));
        }

        let image_url = resp.hdurl.as_deref().unwrap_or(&resp.url).to_string();
        let ext = image_url.rsplit('.').next().unwrap_or("jpg");
        let dest = cache::download(&self.client, &image_url, ext, paths).await?;

        Ok(Wallpaper {
            path: dest.to_string_lossy().into(),
            source_id: self.id.clone(),
            title: Some(resp.title),
            description: Some(resp.explanation),
            author: resp.copyright,
            source_url: Some(image_url),
            ..Wallpaper::new("", &self.id)
        })
    }
}
