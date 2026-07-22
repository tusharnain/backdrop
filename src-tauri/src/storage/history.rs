use rusqlite::{params, Connection};
use crate::{domain::wallpaper::Wallpaper, error::Result};

pub struct HistoryStore {
    conn: Connection,
}

impl HistoryStore {
    pub fn open(paths: &super::paths::AppPaths) -> Result<Self> {
        let conn = Connection::open(&paths.history_db)?;
        let store = Self { conn };
        store.migrate()?;
        Ok(store)
    }

    fn migrate(&self) -> Result<()> {
        self.conn.execute_batch(
            "CREATE TABLE IF NOT EXISTS wallpaper_history (
                id           TEXT PRIMARY KEY,
                path         TEXT NOT NULL,
                source_id    TEXT NOT NULL,
                title        TEXT,
                description  TEXT,
                author       TEXT,
                source_url   TEXT,
                is_favorite  INTEGER NOT NULL DEFAULT 0,
                applied_at   TEXT NOT NULL
            );",
        )?;
        Ok(())
    }

    pub fn insert(&self, w: &Wallpaper) -> Result<()> {
        self.conn.execute(
            "INSERT OR REPLACE INTO wallpaper_history
             (id, path, source_id, title, description, author, source_url, is_favorite, applied_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)",
            params![
                w.id.to_string(),
                w.path,
                w.source_id,
                w.title,
                w.description,
                w.author,
                w.source_url,
                w.is_favorite as i32,
                w.applied_at.to_rfc3339(),
            ],
        )?;
        Ok(())
    }

    pub fn list(&self, limit: usize) -> Result<Vec<Wallpaper>> {
        let mut stmt = self.conn.prepare(
            "SELECT id, path, source_id, title, description, author, source_url, is_favorite, applied_at
             FROM wallpaper_history
             ORDER BY applied_at DESC
             LIMIT ?1",
        )?;

        let rows = stmt.query_map(params![limit as i64], |row| {
            Ok((
                row.get::<_, String>(0)?,
                row.get::<_, String>(1)?,
                row.get::<_, String>(2)?,
                row.get::<_, Option<String>>(3)?,
                row.get::<_, Option<String>>(4)?,
                row.get::<_, Option<String>>(5)?,
                row.get::<_, Option<String>>(6)?,
                row.get::<_, i32>(7)?,
                row.get::<_, String>(8)?,
            ))
        })?;

        let mut results = Vec::new();
        for row in rows {
            let (id, path, source_id, title, description, author, source_url, is_fav, applied_at) =
                row?;
            results.push(Wallpaper {
                id: uuid::Uuid::parse_str(&id).unwrap_or_default(),
                path,
                source_id,
                title,
                description,
                author,
                source_url,
                is_favorite: is_fav != 0,
                applied_at: chrono::DateTime::parse_from_rfc3339(&applied_at)
                    .map(|dt| dt.with_timezone(&chrono::Utc))
                    .unwrap_or_default(),
            });
        }

        Ok(results)
    }

    pub fn set_favorite(&self, id: &uuid::Uuid, is_favorite: bool) -> Result<()> {
        self.conn.execute(
            "UPDATE wallpaper_history SET is_favorite = ?1 WHERE id = ?2",
            params![is_favorite as i32, id.to_string()],
        )?;
        Ok(())
    }
}
