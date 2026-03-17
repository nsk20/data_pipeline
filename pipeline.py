"""
Main pipeline orchestrator.
Coordinates CSV reading, Google Places search, Wikipedia enrichment, and DB storage.
"""
import pandas as pd
import time
import logging
import sys
from typing import Optional, List
from datetime import datetime

from config import PipelineConfig
from database import Database
from google_places_client import GooglePlacesClient
from wikipedia_client import WikipediaClient
from models import City, Place
import place_categories

logger = logging.getLogger(__name__)


class CityPlacesPipeline:
    """Main pipeline for discovering and enriching city places."""
    
    def __init__(self, config: PipelineConfig):
        self.config = config
        self.db = Database(config.database_path)
        self.google_client = GooglePlacesClient(config)
        self.wiki_client = WikipediaClient(config, self.db)
        self._cities_df = None
    
    def load_cities(self) -> pd.DataFrame:
        """Load cities from CSV file."""
        if self._cities_df is None:
            logger.info(f"Loading cities from {self.config.cities_csv_path}")
            self._cities_df = pd.read_csv(self.config.cities_csv_path)
            logger.info(f"Loaded {len(self._cities_df)} cities")
        return self._cities_df
    
    def get_cities_for_country(self, country_name: str) -> pd.DataFrame:
        """Get all cities for a specific country."""
        df = self.load_cities()
        country_cities = df[df['country_name'].str.lower() == country_name.lower()]
        logger.info(f"Found {len(country_cities)} cities in {country_name}")
        return country_cities
    
    def get_city(self, city_name: str, country_name: str) -> Optional[pd.Series]:
        """Get a specific city by name and country."""
        df = self.load_cities()
        match = df[
            (df['city_name'].str.lower() == city_name.lower()) & 
            (df['country_name'].str.lower() == country_name.lower())
        ]
        if len(match) == 0:
            logger.warning(f"City not found: {city_name}, {country_name}")
            return None
        return match.iloc[0]
    
    def get_available_countries(self) -> List[str]:
        """Get list of all countries in the CSV."""
        df = self.load_cities()
        return sorted(df['country_name'].dropna().unique().tolist())
    
    def get_available_cities(self, country_name: str) -> List[str]:
        """Get list of all cities for a country."""
        cities = self.get_cities_for_country(country_name)
        return sorted(cities['city_name'].tolist())
    
    # ── Core Pipeline Methods ─────────────────────────────────────
    
    def run_for_country(
        self,
        country_name: str,
        category_groups: Optional[List[str]] = None,
        category_names: Optional[List[str]] = None,
        skip_completed: bool = True,
        enrich_wikipedia: bool = True
    ):
        """
        Run the pipeline for all cities in a country.
        
        Args:
            country_name: Country to process
            category_groups: Optional filter for category groups
            category_names: Optional filter for category names
            skip_completed: Skip already completed city+category combinations
            enrich_wikipedia: Whether to fetch Wikipedia summaries
        """
        cities = self.get_cities_for_country(country_name)
        if cities.empty:
            logger.error(f"No cities found for country: {country_name}")
            return
        
        queries = self._get_filtered_queries(category_groups, category_names)
        total_tasks = len(cities) * len(queries)
        
        logger.info(
            f"Starting pipeline for {country_name}: "
            f"{len(cities)} cities × {len(queries)} categories = {total_tasks} tasks"
        )
        
        completed_tasks = 0
        skipped_tasks = 0
        
        for city_idx, (_, city_row) in enumerate(cities.iterrows()):
            city_id = int(city_row['city_id'])
            city_name = city_row['city_name']
            
            logger.info(
                f"\n{'='*60}\n"
                f"City [{city_idx+1}/{len(cities)}]: {city_name}, {country_name}\n"
                f"{'='*60}"
            )
            
            for query_idx, query_def in enumerate(queries):
                category_name = query_def['category_name']
                category_group = query_def['category_group']
                
                # Check if already completed
                if skip_completed and self.db.is_completed(city_id, category_name):
                    skipped_tasks += 1
                    logger.debug(
                        f"  Skipping (completed): {category_name} in {city_name}"
                    )
                    continue
                
                # Mark as in progress
                self.db.mark_progress(
                    city_id, city_name, country_name,
                    category_name, category_group, "in_progress"
                )
                
                try:
                    # Search Google Places
                    places = self.google_client.search_places(
                        query=query_def['query'],
                        city_name=city_name,
                        country_name=country_name,
                        city_id=city_id,
                        category_name=category_name,
                        category_group=category_group
                    )
                    
                    # Store places
                    inserted = self.db.insert_places(places)
                    
                    # Enrich with Wikipedia if enabled
                    wiki_enriched = 0
                    if enrich_wikipedia and places:
                        place_dicts = [
                            {
                                'id': None,  # Will need to look up
                                'name': p.name,
                                'city_name': p.city_name,
                                'country_name': p.country_name
                            }
                            for p in places
                        ]
                        # Get the actual DB IDs for the places we just inserted
                        db_places = self.db.get_places_without_wikipedia(
                            country_name=country_name,
                            city_name=city_name,
                            limit=len(places) * 2
                        )
                        if db_places:
                            wiki_enriched = self.wiki_client.enrich_places_batch(
                                db_places, country_name
                            )
                    
                    # Mark as completed
                    self.db.mark_progress(
                        city_id, city_name, country_name,
                        category_name, category_group, "completed",
                        places_found=len(places)
                    )
                    
                    completed_tasks += 1
                    logger.info(
                        f"  ✓ {category_name}: {len(places)} found, "
                        f"{inserted} new, {wiki_enriched} wiki-enriched"
                    )
                    
                except Exception as e:
                    self.db.mark_progress(
                        city_id, city_name, country_name,
                        category_name, category_group, "failed",
                        error_message=str(e)[:500]
                    )
                    logger.error(
                        f"  ✗ Failed {category_name} in {city_name}: {e}"
                    )
                
                # Delay between queries
                time.sleep(self.config.google_places_query_delay)
            
            # Delay between cities
            time.sleep(self.config.google_places_city_delay)
            
            # Progress report every N cities
            if (city_idx + 1) % 10 == 0:
                self._log_progress(
                    city_idx + 1, len(cities), 
                    completed_tasks, skipped_tasks, total_tasks
                )
        
        # Final summary
        logger.info(
            f"\n{'='*60}\n"
            f"Pipeline Complete for {country_name}\n"
            f"  Tasks completed: {completed_tasks}\n"
            f"  Tasks skipped: {skipped_tasks}\n"
            f"  Total places: {self.db.get_place_count(country_name=country_name)}\n"
            f"  Google API requests: {self.google_client.request_count}\n"
            f"  Wikipedia requests: {self.wiki_client.request_count}\n"
            f"{'='*60}"
        )
    
    def run_for_city(
        self,
        country_name: str,
        city_name: str,
        category_groups: Optional[List[str]] = None,
        category_names: Optional[List[str]] = None,
        skip_completed: bool = True,
        enrich_wikipedia: bool = True
    ):
        """
        Run the pipeline for a specific city.
        
        Args:
            country_name: Country name
            city_name: City name
            category_groups: Optional filter for category groups
            category_names: Optional filter for category names
            skip_completed: Skip already completed categories
            enrich_wikipedia: Whether to fetch Wikipedia summaries
        """
        city_row = self.get_city(city_name, country_name)
        if city_row is None:
            logger.error(f"City not found: {city_name}, {country_name}")
            return
        
        city_id = int(city_row['city_id'])
        queries = self._get_filtered_queries(category_groups, category_names)
        
        logger.info(
            f"Starting pipeline for {city_name}, {country_name}: "
            f"{len(queries)} categories"
        )
        
        for query_idx, query_def in enumerate(queries):
            category_name = query_def['category_name']
            category_group = query_def['category_group']
            
            if skip_completed and self.db.is_completed(city_id, category_name):
                logger.debug(f"  Skipping (completed): {category_name}")
                continue
            
            self.db.mark_progress(
                city_id, city_name, country_name,
                category_name, category_group, "in_progress"
            )
            
            try:
                places = self.google_client.search_places(
                    query=query_def['query'],
                    city_name=city_name,
                    country_name=country_name,
                    city_id=city_id,
                    category_name=category_name,
                    category_group=category_group
                )
                
                inserted = self.db.insert_places(places)
                
                wiki_enriched = 0
                if enrich_wikipedia and places:
                    db_places = self.db.get_places_without_wikipedia(
                        country_name=country_name,
                        city_name=city_name,
                        limit=len(places) * 2
                    )
                    if db_places:
                        wiki_enriched = self.wiki_client.enrich_places_batch(
                            db_places, country_name
                        )
                
                self.db.mark_progress(
                    city_id, city_name, country_name,
                    category_name, category_group, "completed",
                    places_found=len(places)
                )
                
                logger.info(
                    f"  [{query_idx+1}/{len(queries)}] {category_name}: "
                    f"{len(places)} found, {inserted} new, {wiki_enriched} wiki"
                )
                
            except Exception as e:
                self.db.mark_progress(
                    city_id, city_name, country_name,
                    category_name, category_group, "failed",
                    error_message=str(e)[:500]
                )
                logger.error(f"  ✗ Failed {category_name}: {e}")
            
            time.sleep(self.config.google_places_query_delay)
        
        total_places = self.db.get_place_count(
            country_name=country_name, city_name=city_name
        )
        logger.info(
            f"Completed {city_name}: {total_places} total places in DB"
        )
    
    def run_wikipedia_enrichment(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        batch_size: int = 100
    ):
        """
        Run Wikipedia enrichment for places that don't have summaries.
        Can be run independently after Google Places fetching.
        """
        logger.info(
            f"Starting Wikipedia enrichment "
            f"(country={country_name}, city={city_name})"
        )
        
        total_enriched = 0
        
        while True:
            places = self.db.get_places_without_wikipedia(
                country_name=country_name,
                city_name=city_name,
                limit=batch_size
            )
            
            if not places:
                break
            
            c_name = country_name or places[0].get('country_name', '')
            enriched = self.wiki_client.enrich_places_batch(places, c_name)
            total_enriched += enriched
            
            logger.info(
                f"  Batch enriched: {enriched}/{len(places)} "
                f"(total: {total_enriched})"
            )
            
            # If none were enriched in this batch, remaining might all fail too
            if enriched == 0:
                logger.info("  No enrichment in last batch, moving on")
                break
        
        logger.info(f"Wikipedia enrichment complete. Total enriched: {total_enriched}")
    
    # ── Helper Methods ────────────────────────────────────────────
    
    def _get_filtered_queries(
        self,
        category_groups: Optional[List[str]] = None,
        category_names: Optional[List[str]] = None
    ) -> list:
        """Get queries filtered by category groups and/or names."""
        queries = place_categories.get_all_queries()
        
        if category_groups:
            groups_lower = [g.lower() for g in category_groups]
            queries = [
                q for q in queries 
                if q['category_group'].lower() in groups_lower
            ]
        
        if category_names:
            names_lower = [n.lower() for n in category_names]
            queries = [
                q for q in queries 
                if q['category_name'].lower() in names_lower
            ]
        
        if not queries:
            logger.warning("No matching categories found with the given filters")
        
        return queries
    
    def _log_progress(
        self, current_city: int, total_cities: int,
        completed: int, skipped: int, total: int
    ):
        """Log progress update."""
        pct = ((completed + skipped) / total * 100) if total > 0 else 0
        logger.info(
            f"\n--- Progress: {current_city}/{total_cities} cities, "
            f"{completed} completed, {skipped} skipped "
            f"({pct:.1f}%) ---\n"
            f"    Google API requests: {self.google_client.request_count}\n"
            f"    Wikipedia requests: {self.wiki_client.request_count}\n"
            f"    Total places in DB: {self.db.get_place_count()}"
        )
    
    def get_stats(self) -> dict:
        """Get pipeline statistics."""
        return self.db.get_stats()
    
    def print_stats(self):
        """Print formatted pipeline statistics."""
        stats = self.get_stats()
        print(f"\n{'='*60}")
        print(f"Pipeline Statistics")
        print(f"{'='*60}")
        print(f"  Total places:          {stats['total_places']:,}")
        print(f"  With Wikipedia:        {stats['places_with_wikipedia']:,}")
        print(f"  Unique cities:         {stats['unique_cities']:,}")
        print(f"  Unique countries:      {stats['unique_countries']:,}")
        
        if stats.get('progress'):
            print(f"\n  Progress:")
            for status, count in stats['progress'].items():
                print(f"    {status:15s}: {count:,}")
        
        if stats.get('by_category'):
            print(f"\n  By Category Group:")
            for cat, count in stats['by_category'].items():
                print(f"    {cat:35s}: {count:,}")
        
        if stats.get('top_countries'):
            print(f"\n  Top Countries:")
            for country, count in list(stats['top_countries'].items())[:10]:
                print(f"    {country:30s}: {count:,}")
        
        print(f"{'='*60}\n")