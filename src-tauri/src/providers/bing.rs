use async_trait::async_trait;
use serde::Deserialize;
use crate::{
    domain::wallpaper::Wallpaper,
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};
use super::{cache, traits::Provider};

const BING_API: &str =
    "https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt=en-US";

#[derive(Deserialize)]
struct BingResponse {
    images: Vec<BingImage>,
}

#[derive(Deserialize)]
struct BingImage {
    url: String,
    title: String,
    copyright: String,
}

pub struct BingProvider {
    id: String,
    client: reqwest::Client,
}

impl BingProvider {
    pub fn new(id: String) -> Self {
        Self { id, client: reqwest::Client::new() }
    }
}

#[async_trait]
impl Provider for BingProvider {
    fn id(&self) -> &str { &self.id }
    fn name(&self) -> &str { "Bing Daily" }

    async fn next(&self, paths: &AppPaths) -> Result<Wallpaper> {
        let resp: BingResponse = self
            .client
            .get(BING_API)
            .send()
            .await?
            .json()
            .await?;

        let img = resp
            .images
            .into_iter()
            .next()
            .ok_or_else(|| BackdropError::Provider("Bing returned no images".into()))?;

        let image_url = format!("https://www.bing.com{}&1920x1080", img.url);
        let dest = cache::download(&self.client, &image_url, "jpg", paths).await?;

        Ok(Wallpaper {
            path: dest.to_string_lossy().into(),
            source_id: self.id.clone(),
            title: Some(img.title),
            description: Some(img.copyright),
            source_url: Some(image_url),
            ..Wallpaper::new("", &self.id)
        })
    }
}
