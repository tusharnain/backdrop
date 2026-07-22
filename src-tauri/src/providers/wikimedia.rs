use async_trait::async_trait;
use serde::Deserialize;
use crate::{
    domain::wallpaper::Wallpaper,
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};
use super::{cache, traits::Provider};

#[derive(Deserialize)]
struct WikiResponse {
    query: WikiQuery,
}

#[derive(Deserialize)]
struct WikiQuery {
    pages: Vec<WikiPage>,
}

#[derive(Deserialize)]
struct WikiPage {
    images: Option<Vec<WikiImage>>,
}

#[derive(Deserialize)]
struct WikiImage {
    title: String,
}

#[derive(Deserialize)]
struct WikiImageInfo {
    query: WikiImageInfoQuery,
}

#[derive(Deserialize)]
struct WikiImageInfoQuery {
    pages: Vec<WikiImageInfoPage>,
}

#[derive(Deserialize)]
struct WikiImageInfoPage {
    title: String,
    imageinfo: Option<Vec<WikiImageInfoItem>>,
}

#[derive(Deserialize)]
struct WikiImageInfoItem {
    url: String,
    #[serde(rename = "descriptionurl")]
    description_url: String,
    extmetadata: Option<WikiMetadata>,
}

#[derive(Deserialize)]
struct WikiMetadata {
    #[serde(rename = "ImageDescription")]
    image_description: Option<WikiMetaValue>,
    #[serde(rename = "Artist")]
    artist: Option<WikiMetaValue>,
}

#[derive(Deserialize)]
struct WikiMetaValue {
    value: String,
}

pub struct WikimediaProvider {
    id: String,
    client: reqwest::Client,
}

impl WikimediaProvider {
    pub fn new(id: String) -> Self {
        Self {
            id,
            client: reqwest::Client::builder()
                .user_agent("backdrop-app/0.1")
                .build()
                .unwrap_or_default(),
        }
    }
}

#[async_trait]
impl Provider for WikimediaProvider {
    fn id(&self) -> &str { &self.id }
    fn name(&self) -> &str { "Wikimedia POTD" }

    async fn next(&self, paths: &AppPaths) -> Result<Wallpaper> {
        let today = chrono::Utc::now().format("%Y-%m-%d").to_string();
        let api_url = format!(
            "https://en.wikipedia.org/w/api.php?action=query&titles=Template:POTD/{}&prop=images&format=json&formatversion=2",
            today
        );

        let resp: WikiResponse = self.client.get(&api_url).send().await?.json().await?;

        let image_title = resp
            .query
            .pages
            .into_iter()
            .next()
            .and_then(|p| p.images)
            .and_then(|imgs| imgs.into_iter().find(|i| !i.title.contains("Commons-logo")))
            .map(|i| i.title)
            .ok_or_else(|| BackdropError::Provider("No Wikimedia POTD image found".into()))?;

        let info_url = format!(
            "https://en.wikipedia.org/w/api.php?action=query&titles={}&prop=imageinfo&iiprop=url|extmetadata&format=json&formatversion=2",
            urlencoding::encode(&image_title)
        );

        let info: WikiImageInfo = self.client.get(&info_url).send().await?.json().await?;

        let page = info
            .query
            .pages
            .into_iter()
            .next()
            .ok_or_else(|| BackdropError::Provider("Wikimedia imageinfo empty".into()))?;

        let item = page
            .imageinfo
            .and_then(|ii| ii.into_iter().next())
            .ok_or_else(|| BackdropError::Provider("No imageinfo returned".into()))?;

        let ext = item.url.rsplit('.').next().unwrap_or("jpg");
        let dest = cache::download(&self.client, &item.url, ext, paths).await?;

        let title = page.title.strip_prefix("File:").unwrap_or(&page.title).to_string();
        let description = item
            .extmetadata
            .as_ref()
            .and_then(|m| m.image_description.as_ref())
            .map(|v| strip_html(&v.value));
        let author = item
            .extmetadata
            .as_ref()
            .and_then(|m| m.artist.as_ref())
            .map(|v| strip_html(&v.value));

        Ok(Wallpaper {
            path: dest.to_string_lossy().into(),
            source_id: self.id.clone(),
            title: Some(title),
            description,
            author,
            source_url: Some(item.description_url),
            ..Wallpaper::new("", &self.id)
        })
    }
}

fn strip_html(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut in_tag = false;
    for ch in s.chars() {
        match ch {
            '<' => in_tag = true,
            '>' => in_tag = false,
            _ if !in_tag => out.push(ch),
            _ => {}
        }
    }
    out.trim().to_string()
}
