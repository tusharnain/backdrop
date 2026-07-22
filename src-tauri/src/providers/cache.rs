use std::path::PathBuf;
use sha2::{Digest, Sha256};
use crate::{error::Result, storage::paths::AppPaths};

/// Downloads `url` into the app cache dir, keyed by a SHA-256 hash of the URL.
/// Returns the local file path. Skips the download if the file already exists.
pub async fn download(
    client: &reqwest::Client,
    url: &str,
    ext: &str,
    paths: &AppPaths,
) -> Result<PathBuf> {
    let hash = format!("{:x}", Sha256::digest(url.as_bytes()));
    let dest = paths.cache_dir.join(format!("{}.{}", &hash[..24], ext));

    if dest.exists() {
        return Ok(dest);
    }

    let bytes = client.get(url).send().await?.bytes().await?;
    std::fs::write(&dest, &bytes)?;
    Ok(dest)
}
