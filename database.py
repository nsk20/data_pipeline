"""
Database layer using SQLite for storing places and tracking progress.
"""
import sqlite3
import json
import logging
from typing import List, Optional, Tuple
from datetime import datetime
from contextlib import contextmanager

from models import Place, PipelineProgress

logger = logging.getLogger(__name__)


class Database:
    """SQLite database manager for the pipeline."""

    def __init__(self, db_path: str = "city_places.db"):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self):
        with self._get_connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS places (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    google_place_id TEXT,
                    name TEXT NOT NULL,
                    formatted_address TEXT,
                    city_id INTEGER,
                    city_name TEXT,
                    state_name TEXT,
                    country_name TEXT,
                    category_name TEXT,
                    category_group TEXT,
                    query_used TEXT,
                    latitude REAL,
                    longitude REAL,
                    rating REAL,
                    user_ratings_total INTEGER,
                    types TEXT,
                    editorial_summary TEXT,
                    opening_hours TEXT,
                    wikipedia_summary TEXT,
                    wikipedia_language TEXT,
                    wikipedia_url TEXT,
                    created_at TEXT DEFAULT (datetime('now')),
                    updated_at TEXT DEFAULT (datetime('now')),
                    UNIQUE(google_place_id, city_id, category_name)
                );

                CREATE INDEX IF NOT EXISTS idx_places_city
                    ON places(city_id);
                CREATE INDEX IF NOT EXISTS idx_places_country
                    ON places(country_name);
                CREATE INDEX IF NOT EXISTS idx_places_state
                    ON places(state_name);
                CREATE INDEX IF NOT EXISTS idx_places_category
                    ON places(category_group, category_name);
                CREATE INDEX IF NOT EXISTS idx_places_google_id
                    ON places(google_place_id);
                CREATE INDEX IF NOT EXISTS idx_places_city_name
                    ON places(city_name);

                CREATE TABLE IF NOT EXISTS pipeline_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    country_name TEXT NOT NULL,
                    state_name TEXT,
                    city_id INTEGER NOT NULL,
                    city_name TEXT NOT NULL,
                    category_group TEXT,
                    category_name TEXT,
                    status TEXT DEFAULT 'pending',
                    places_found INTEGER DEFAULT 0,
                    error_message TEXT,
                    started_at TEXT,
                    completed_at TEXT,
                    UNIQUE(city_id, category_name)
                );

                CREATE INDEX IF NOT EXISTS idx_progress_status
                    ON pipeline_progress(status);
                CREATE INDEX IF NOT EXISTS idx_progress_country
                    ON pipeline_progress(country_name);

                CREATE TABLE IF NOT EXISTS wikipedia_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    place_name TEXT NOT NULL,
                    city_name TEXT NOT NULL,
                    country_name TEXT,
                    language TEXT,
                    summary TEXT,
                    url TEXT,
                    fetched_at TEXT DEFAULT (datetime('now')),
                    UNIQUE(place_name, city_name, language)
                );

                CREATE INDEX IF NOT EXISTS idx_wiki_cache
                    ON wikipedia_cache(place_name, city_name);
            """)
            self._migrate_add_columns(conn)

        logger.info(f"Database initialized at {self.db_path}")

    def _migrate_add_columns(self, conn):
        """Add new columns if they don't exist (safe migration)."""
        # Places table migrations
        places_cols = {
            row[1]
            for row in conn.execute("PRAGMA table_info(places)").fetchall()
        }
        places_migrations = [
            ("editorial_summary", "TEXT"),
            ("opening_hours", "TEXT"),
            ("state_name", "TEXT"),
        ]
        for col_name, col_type in places_migrations:
            if col_name not in places_cols:
                conn.execute(
                    f"ALTER TABLE places ADD COLUMN {col_name} {col_type}"
                )
                logger.info(f"Migrated: added '{col_name}' to places table")

        # Progress table migrations
        progress_cols = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(pipeline_progress)"
            ).fetchall()
        }
        if "state_name" not in progress_cols:
            conn.execute(
                "ALTER TABLE pipeline_progress ADD COLUMN state_name TEXT"
            )
            logger.info("Migrated: added 'state_name' to pipeline_progress")

    # ── Place Operations ──────────────────────────────────────────

    def insert_places(self, places: List[Place]) -> int:
        if not places:
            return 0

        inserted = 0
        with self._get_connection() as conn:
            for place in places:
                try:
                    conn.execute("""
                        INSERT OR IGNORE INTO places (
                            google_place_id, name, formatted_address,
                            city_id, city_name, state_name, country_name,
                            category_name, category_group, query_used,
                            latitude, longitude, rating, user_ratings_total,
                            types, editorial_summary, opening_hours,
                            wikipedia_summary, wikipedia_language, wikipedia_url
                        ) VALUES (
                            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                        )
                    """, (
                        place.google_place_id, place.name,
                        place.formatted_address,
                        place.city_id, place.city_name,
                        place.state_name, place.country_name,
                        place.category_name, place.category_group,
                        place.query_used,
                        place.latitude, place.longitude,
                        place.rating, place.user_ratings_total,
                        place.types,
                        place.editorial_summary, place.opening_hours,
                        place.wikipedia_summary, place.wikipedia_language,
                        place.wikipedia_url,
                    ))
                    if conn.total_changes:
                        inserted += 1
                except sqlite3.IntegrityError:
                    pass

        logger.debug(f"Inserted {inserted}/{len(places)} places")
        return inserted

    def update_place_wikipedia(
        self, place_id: int, summary: str,
        language: str, url: Optional[str] = None
    ):
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE places
                SET wikipedia_summary = ?, wikipedia_language = ?,
                    wikipedia_url = ?, updated_at = datetime('now')
                WHERE id = ?
            """, (summary, language, url, place_id))

    def get_places_without_wikipedia(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        limit: int = 100,
    ) -> List[dict]:
        query = """
            SELECT id, name, city_name, state_name, country_name, category_name
            FROM places
            WHERE wikipedia_summary IS NULL
        """
        params = []
        if country_name:
            query += " AND country_name = ?"
            params.append(country_name)
        if city_name:
            query += " AND city_name = ?"
            params.append(city_name)
        query += " LIMIT ?"
        params.append(limit)

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def get_places_by_city(self, city_id: int) -> List[dict]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM places WHERE city_id = ? "
                "ORDER BY category_group, name",
                (city_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def get_places_by_country(self, country_name: str) -> List[dict]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM places WHERE country_name = ? "
                "ORDER BY state_name, city_name, category_group, name",
                (country_name,),
            ).fetchall()
            return [dict(row) for row in rows]

    def get_all_places(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        category_group: Optional[str] = None,
        category_name: Optional[str] = None,
    ) -> List[dict]:
        query = "SELECT * FROM places WHERE 1=1"
        params = []
        if country_name:
            query += " AND country_name = ?"
            params.append(country_name)
        if city_name:
            query += " AND city_name = ?"
            params.append(city_name)
        if category_group:
            query += " AND category_group = ?"
            params.append(category_group)
        if category_name:
            query += " AND category_name = ?"
            params.append(category_name)
        query += " ORDER BY country_name, state_name, city_name, category_group, name"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def get_place_count(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
    ) -> int:
        query = "SELECT COUNT(*) FROM places WHERE 1=1"
        params = []
        if country_name:
            query += " AND country_name = ?"
            params.append(country_name)
        if city_name:
            query += " AND city_name = ?"
            params.append(city_name)
        with self._get_connection() as conn:
            return conn.execute(query, params).fetchone()[0]

    # ── Progress Tracking ─────────────────────────────────────────

    def mark_progress(
        self,
        city_id: int,
        city_name: str,
        country_name: str,
        category_name: str,
        category_group: str,
        status: str,
        places_found: int = 0,
        error_message: Optional[str] = None,
        state_name: Optional[str] = None,
    ):
        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            conn.execute("""
                INSERT INTO pipeline_progress
                    (country_name, state_name, city_id, city_name,
                     category_group, category_name,
                     status, places_found, error_message,
                     started_at, completed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(city_id, category_name) DO UPDATE SET
                    status = excluded.status,
                    places_found = excluded.places_found,
                    error_message = excluded.error_message,
                    completed_at = CASE
                        WHEN excluded.status IN ('completed', 'failed') THEN ?
                        ELSE completed_at
                    END
            """, (
                country_name, state_name, city_id, city_name,
                category_group, category_name,
                status, places_found, error_message, now,
                now if status == "in_progress" else None,
                now,
            ))

    def is_completed(self, city_id: int, category_name: str) -> bool:
        with self._get_connection() as conn:
            row = conn.execute("""
                SELECT status FROM pipeline_progress
                WHERE city_id = ? AND category_name = ?
            """, (city_id, category_name)).fetchone()
            return row is not None and row["status"] == "completed"

    def get_progress_summary(
        self, country_name: Optional[str] = None
    ) -> dict:
        query = "SELECT status, COUNT(*) as count FROM pipeline_progress"
        params = []
        if country_name:
            query += " WHERE country_name = ?"
            params.append(country_name)
        query += " GROUP BY status"
        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return {row["status"]: row["count"] for row in rows}

    # ── Wikipedia Cache ───────────────────────────────────────────

    def get_cached_wikipedia(
        self, place_name: str, city_name: str, language: str = "en"
    ) -> Optional[dict]:
        with self._get_connection() as conn:
            row = conn.execute("""
                SELECT summary, url, language FROM wikipedia_cache
                WHERE place_name = ? AND city_name = ? AND language = ?
            """, (place_name, city_name, language)).fetchone()
            return dict(row) if row else None

    def cache_wikipedia(
        self, place_name: str, city_name: str,
        country_name: str, language: str,
        summary: str, url: Optional[str] = None,
    ):
        with self._get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO wikipedia_cache
                    (place_name, city_name, country_name, language, summary, url)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (place_name, city_name, country_name, language, summary, url))

    # ── Stats ─────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        with self._get_connection() as conn:
            stats = {}
            stats["total_places"] = conn.execute(
                "SELECT COUNT(*) FROM places"
            ).fetchone()[0]
            stats["places_with_wikipedia"] = conn.execute(
                "SELECT COUNT(*) FROM places "
                "WHERE wikipedia_summary IS NOT NULL"
            ).fetchone()[0]
            stats["places_with_editorial"] = conn.execute(
                "SELECT COUNT(*) FROM places "
                "WHERE editorial_summary IS NOT NULL "
                "AND editorial_summary != 'No summary available'"
            ).fetchone()[0]
            stats["unique_cities"] = conn.execute(
                "SELECT COUNT(DISTINCT city_id) FROM places"
            ).fetchone()[0]
            stats["unique_countries"] = conn.execute(
                "SELECT COUNT(DISTINCT country_name) FROM places"
            ).fetchone()[0]

            rows = conn.execute("""
                SELECT category_group, COUNT(*) as count
                FROM places GROUP BY category_group ORDER BY count DESC
            """).fetchall()
            stats["by_category"] = {
                row["category_group"]: row["count"] for row in rows
            }

            rows = conn.execute("""
                SELECT country_name, COUNT(*) as count
                FROM places GROUP BY country_name
                ORDER BY count DESC LIMIT 20
            """).fetchall()
            stats["top_countries"] = {
                row["country_name"]: row["count"] for row in rows
            }

            stats["progress"] = self.get_progress_summary()
            return stats