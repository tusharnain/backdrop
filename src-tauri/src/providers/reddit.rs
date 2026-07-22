use async_trait::async_trait;
use rand::seq::IteratorRandom;
use serde::Deserialize;
use crate::{
    domain::wallpaper::Wallpaper,
    error::{BackdropError, Result},
    storage::paths::AppPaths,
};
use super::{cache, traits::Provider};

static IMAGE_EXTS: &[&str] = &["jpg", "jpeg", "png", "webp"];

#[derive(Deserialize)]
struct RedditListing {
    data: RedditListingData,
}

#[derive(Deserialize)]
struct RedditListingData {
    children: Vec<RedditChild>,
}

#[derive(Deserialize)]
struct RedditChild {
    data: RedditPost,
}

#[derive(Deserialize)]
struct RedditPost {
    title: String,
    url: String,
    author: String,
    permalink: String,
    is_video: bool,
}

pub struct RedditProvider {
    id: String,
    subreddit: String,
    client: reqwest::Client,
}

impl RedditProvider {
    pub fn new(id: String, subreddit: String) -> Self {
        Self {
            id,
            subreddit,
            client: reqwest::Client::builder()
                .user_agent("backdrop-app/0.1")
                .build()
                .unwrap_or_default(),
        }
    }
}

#[async_trait]
impl Provider for RedditProvider {
    fn id(&self) -> &str { &self.id }
    fn name(&self) -> &str { "Reddit" }

    async fn next(&self, paths: &AppPaths) -> Result<Wallpaper> {
        let url = format!(
            "https://www.reddit.com/r/{}/hot.json?limit=50",
            self.subreddit
        );
        let listing: RedditListing = self.client.get(&url).send().await?.json().await?;

        let post = listing
            .data
            .children
            .into_iter()
            .map(|c| c.data)
            .filter(|p| {
                !p.is_video
                    && p.url
                        .rsplit('.')
                        .next()
                        .map(|ext| IMAGE_EXTS.contains(&ext.to_lowercase().as_str()))
                        .unwrap_or(false)
            })
            .choose(&mut rand::thread_rng())
            .ok_or_else(|| {
                BackdropError::Provider(format!("No images in r/{}", self.subreddit))
            })?;

        let ext = post.url.rsplit('.').next().unwrap_or("jpg");
        let dest = cache::download(&self.client, &post.url, ext, paths).await?;

        Ok(Wallpaper {
            path: dest.to_string_lossy().into(),
            source_id: self.id.clone(),
            title: Some(post.title),
            author: Some(post.author),
            source_url: Some(format!("https://reddit.com{}", post.permalink)),
            ..Wallpaper::new("", &self.id)
        })
    }
}
