use std::{collections::HashMap, sync::Arc};
use rand::seq::IteratorRandom;
use crate::domain::source::{Source, SourceKind};
use super::{
    bing::BingProvider, local::LocalProvider, nasa_apod::NasaApodProvider,
    reddit::RedditProvider, traits::Provider, unsplash::UnsplashProvider,
    wikimedia::WikimediaProvider,
};

pub struct ProviderRegistry {
    providers: HashMap<String, Arc<dyn Provider>>,
}

impl ProviderRegistry {
    pub fn build(sources: &[Source]) -> Self {
        let mut providers: HashMap<String, Arc<dyn Provider>> = HashMap::new();

        for source in sources.iter().filter(|s| s.enabled) {
            let id = source.id.to_string();
            let p: Arc<dyn Provider> = match source.kind {
                SourceKind::Local => {
                    let path = source.config["path"].as_str().unwrap_or("").to_string();
                    Arc::new(LocalProvider::new(id.clone(), source.name.clone(), path))
                }
                SourceKind::Bing => Arc::new(BingProvider::new(id.clone())),
                SourceKind::NasaApod => Arc::new(NasaApodProvider::new(
                    id.clone(),
                    source.config["api_key"].as_str().map(String::from),
                )),
                SourceKind::Unsplash => Arc::new(UnsplashProvider::new(
                    id.clone(),
                    source.config["query"].as_str().unwrap_or("nature").to_string(),
                    source.config["access_key"].as_str().map(String::from),
                )),
                SourceKind::Reddit => Arc::new(RedditProvider::new(
                    id.clone(),
                    source.config["subreddit"]
                        .as_str()
                        .unwrap_or("EarthPorn")
                        .to_string(),
                )),
                SourceKind::Wikimedia => Arc::new(WikimediaProvider::new(id.clone())),
            };
            providers.insert(id, p);
        }

        Self { providers }
    }

    pub fn get(&self, source_id: &str) -> Option<Arc<dyn Provider>> {
        self.providers.get(source_id).cloned()
    }

    pub fn pick_random(&self) -> Option<Arc<dyn Provider>> {
        self.providers
            .values()
            .choose(&mut rand::thread_rng())
            .cloned()
    }

    pub fn is_empty(&self) -> bool {
        self.providers.is_empty()
    }
}
