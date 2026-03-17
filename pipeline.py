"""
Main pipeline orchestrator.

KEY DESIGN: For each category query:
  1. Fetch places from Google
  2. For EACH place: fetch Wikipedia and attach to the Place object
  3. Write ALL places (with Wikipedia already inline) to DB + CSV + MD
  
This ensures every place entry in CSV and MD is self-contained
with the correct Wikipedia content.
"""
import pandas as pd
import time
import logging
import os
from typing import Optional, List
from datetime import datetime

from config import PipelineConfig
from database import Database
from google_places_client import GooglePlacesClient
from wikipedia_client import WikipediaClient
from file_writer import FileWriter
from csv_exporter import CSVExporter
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
        self.file_writer = FileWriter(config)
        self.csv_exporter = CSVExporter(self.db, output_dir=config.export_dir)
        self._cities_df = None

    def load_cities(self) -> pd.DataFrame:
        if self._cities_df is None:
            logger.info(f"Loading cities from {self.config.cities_csv_path}")
            self._cities_df = pd.read_csv(self.config.cities_csv_path)
            logger.info(f"Loaded {len(self._cities_df)} cities")
        return self._cities_df

    def get_cities_for_country(self, country_name: str) -> pd.DataFrame:
        df = self.load_cities()
        country_cities = df[
            df["country_name"].str.lower() == country_name.lower()
        ]
        logger.info(f"Found {len(country_cities)} cities in {country_name}")
        return country_cities

    def get_city(
        self, city_name: str, country_name: str
    ) -> Optional[pd.Series]:
        df = self.load_cities()
        match = df[
            (df["city_name"].str.lower() == city_name.lower())
            & (df["country_name"].str.lower() == country_name.lower())
        ]
        if len(match) == 0:
            logger.warning(f"City not found: {city_name}, {country_name}")
            return None
        return match.iloc[0]

    def get_available_countries(self) -> List[str]:
        df = self.load_cities()
        return sorted(df["country_name"].dropna().unique().tolist())

    def get_available_cities(self, country_name: str) -> List[str]:
        cities = self.get_cities_for_country(country_name)
        return sorted(cities["city_name"].tolist())

    @staticmethod
    def _safe_str(val) -> str:
        if pd.isna(val):
            return "Unknown"
        return str(val).strip() or "Unknown"

    # ══════════════════════════════════════════════════════════════
    #  CORE: Process one city+category
    #
    #  The key fix: Wikipedia is fetched PER PLACE and attached
    #  to the Place object BEFORE writing to any output.
    # ══════════════════════════════════════════════════════════════

    def _process_city_category(
        self,
        city_id: int,
        city_name: str,
        state_name: str,
        country_name: str,
        query_def: dict,
        enrich_wikipedia: bool,
    ) -> dict:
        """
        Process ONE (city, category) pair:

        1. Google Places API → List[Place]
        2. For each Place: fetch Wikipedia → attach to Place object
        3. Write enriched places to DB  (all at once)
        4. Write enriched places to CSV (all at once, same data)
        5. Write enriched places to MD  (all at once, same data)

        Returns a result dict with counts.
        """
        category_name = query_def["category_name"]
        category_group = query_def["category_group"]

        # ── Step 1: Google Places Search ──────────────────────────
        places = self.google_client.search_places(
            query=query_def["query"],
            city_name=city_name,
            country_name=country_name,
            city_id=city_id,
            category_name=category_name,
            category_group=category_group,
            state_name=state_name,
        )

        # ── Step 2: Enrich each place with Wikipedia ──────────────
        wiki_enriched = 0
        if enrich_wikipedia and places:
            wiki_enriched = self._attach_wikipedia_to_places(
                places, city_name, country_name
            )

        # ── Step 3: Write to DB ───────────────────────────────────
        inserted = self.db.insert_places(places)

        # ── Step 4+5: Write to CSV + MD (same enriched data) ─────
        self.file_writer.write_places(
            places=places,
            country_name=country_name,
            state_name=state_name,
            city_name=city_name,
            city_id=city_id,
            category_name=category_name,
            category_group=category_group,
        )

        editorial_count = sum(
            1
            for p in places
            if p.editorial_summary
            and p.editorial_summary != "No summary available"
        )

        return {
            "places_found": len(places),
            "inserted": inserted,
            "editorial_count": editorial_count,
            "wiki_enriched": wiki_enriched,
        }

    def _attach_wikipedia_to_places(
        self,
        places: List[Place],
        city_name: str,
        country_name: str,
    ) -> int:
        """
        For each Place in the list, fetch its Wikipedia summary
        and attach it directly to the Place object.

        This happens BEFORE any writing to DB/CSV/MD, so all outputs
        get the same complete data.

        Returns count of places that got Wikipedia content.
        """
        enriched = 0
        delay = self.config.wiki_delay

        for i, place in enumerate(places):
            logger.debug(
                f"    Wikipedia [{i+1}/{len(places)}]: {place.name}"
            )

            found = self.wiki_client.fetch_and_attach(place, country_name)

            if found:
                enriched += 1
                logger.info(
                    f"    📖 Wiki ({place.wikipedia_language}): "
                    f"{place.name} "
                    f"({len(place.wikipedia_summary)} chars)"
                )

            # Rate limit between Wikipedia requests
            if delay > 0 and i < len(places) - 1:
                time.sleep(delay)

        return enriched

    # ══════════════════════════════════════════════════════════════
    #  RUN FOR COUNTRY
    # ══════════════════════════════════════════════════════════════

    def run_for_country(
        self,
        country_name: str,
        category_groups: Optional[List[str]] = None,
        category_names: Optional[List[str]] = None,
        skip_completed: bool = True,
        enrich_wikipedia: bool = True,
    ):
        """Run the full pipeline for all cities in a country."""
        cities = self.get_cities_for_country(country_name)
        if cities.empty:
            logger.error(f"No cities found for country: {country_name}")
            return

        queries = self._get_filtered_queries(category_groups, category_names)
        total_tasks = len(cities) * len(queries)

        logger.info(
            f"Starting pipeline for {country_name}: "
            f"{len(cities)} cities × {len(queries)} categories "
            f"= {total_tasks} tasks"
        )
        if self.config.write_csv:
            logger.info(f"  CSV output: {self.config.csv_base_path}")
        if self.config.write_markdown:
            logger.info(f"  MD output:  {self.config.markdown_base_path}")

        completed_tasks = 0
        skipped_tasks = 0

        for city_idx, (_, city_row) in enumerate(cities.iterrows()):
            city_id = int(city_row["city_id"])
            city_name = str(city_row["city_name"])
            state_name = self._safe_str(city_row.get("state_name"))

            logger.info(
                f"\n{'='*60}\n"
                f"City [{city_idx+1}/{len(cities)}]: "
                f"{city_name}, {state_name}, {country_name}\n"
                f"{'='*60}"
            )

            categories_processed = 0

            for query_def in queries:
                cat_name = query_def["category_name"]
                cat_group = query_def["category_group"]

                if skip_completed and self.db.is_completed(
                    city_id, cat_name
                ):
                    skipped_tasks += 1
                    logger.debug(f"  Skipping (completed): {cat_name}")
                    continue

                self.db.mark_progress(
                    city_id, city_name, country_name,
                    cat_name, cat_group, "in_progress",
                    state_name=state_name,
                )

                try:
                    result = self._process_city_category(
                        city_id=city_id,
                        city_name=city_name,
                        state_name=state_name,
                        country_name=country_name,
                        query_def=query_def,
                        enrich_wikipedia=enrich_wikipedia,
                    )

                    self.db.mark_progress(
                        city_id, city_name, country_name,
                        cat_name, cat_group, "completed",
                        places_found=result["places_found"],
                        state_name=state_name,
                    )

                    completed_tasks += 1
                    categories_processed += 1

                    logger.info(
                        f"  ✓ {cat_name}: "
                        f"{result['places_found']} found, "
                        f"{result['inserted']} new, "
                        f"{result['editorial_count']} summaries, "
                        f"{result['wiki_enriched']} wiki"
                    )

                except Exception as e:
                    self.db.mark_progress(
                        city_id, city_name, country_name,
                        cat_name, cat_group, "failed",
                        error_message=str(e)[:500],
                        state_name=state_name,
                    )
                    logger.error(
                        f"  ✗ Failed {cat_name} in {city_name}: {e}"
                    )

                time.sleep(self.config.google_places_query_delay)

            # Finalize city MD
            total_city_places = self.db.get_place_count(
                country_name=country_name, city_name=city_name
            )
            self.file_writer.finalize_city(
                country_name=country_name,
                state_name=state_name,
                city_name=city_name,
                total_places=total_city_places,
                categories_processed=categories_processed,
            )

            time.sleep(self.config.google_places_city_delay)

            if (city_idx + 1) % 10 == 0:
                self._log_progress(
                    city_idx + 1, len(cities),
                    completed_tasks, skipped_tasks, total_tasks,
                )

        self._log_final_summary(
            country_name, completed_tasks, skipped_tasks
        )

    # ══════════════════════════════════════════════════════════════
    #  RUN FOR SINGLE CITY
    # ══════════════════════════════════════════════════════════════

    def run_for_city(
        self,
        country_name: str,
        city_name: str,
        category_groups: Optional[List[str]] = None,
        category_names: Optional[List[str]] = None,
        skip_completed: bool = True,
        enrich_wikipedia: bool = True,
    ):
        """Run the pipeline for a specific city."""
        city_row = self.get_city(city_name, country_name)
        if city_row is None:
            logger.error(f"City not found: {city_name}, {country_name}")
            return

        city_id = int(city_row["city_id"])
        state_name = self._safe_str(city_row.get("state_name"))
        queries = self._get_filtered_queries(category_groups, category_names)

        logger.info(
            f"Starting pipeline for "
            f"{city_name}, {state_name}, {country_name}: "
            f"{len(queries)} categories"
        )
        if self.config.write_csv:
            logger.info(
                f"  CSV: {self.file_writer.get_csv_path_for_city(country_name, state_name, city_name)}"
            )
        if self.config.write_markdown:
            logger.info(
                f"  MD:  {self.file_writer.get_md_path_for_city(country_name, state_name, city_name)}"
            )

        categories_processed = 0

        for query_idx, query_def in enumerate(queries):
            cat_name = query_def["category_name"]
            cat_group = query_def["category_group"]

            if skip_completed and self.db.is_completed(city_id, cat_name):
                logger.debug(f"  Skipping (completed): {cat_name}")
                continue

            self.db.mark_progress(
                city_id, city_name, country_name,
                cat_name, cat_group, "in_progress",
                state_name=state_name,
            )

            try:
                result = self._process_city_category(
                    city_id=city_id,
                    city_name=city_name,
                    state_name=state_name,
                    country_name=country_name,
                    query_def=query_def,
                    enrich_wikipedia=enrich_wikipedia,
                )

                self.db.mark_progress(
                    city_id, city_name, country_name,
                    cat_name, cat_group, "completed",
                    places_found=result["places_found"],
                    state_name=state_name,
                )

                categories_processed += 1

                logger.info(
                    f"  [{query_idx+1}/{len(queries)}] {cat_name}: "
                    f"{result['places_found']} found, "
                    f"{result['inserted']} new, "
                    f"{result['editorial_count']} summaries, "
                    f"{result['wiki_enriched']} wiki"
                )

            except Exception as e:
                self.db.mark_progress(
                    city_id, city_name, country_name,
                    cat_name, cat_group, "failed",
                    error_message=str(e)[:500],
                    state_name=state_name,
                )
                logger.error(f"  ✗ Failed {cat_name}: {e}")

            time.sleep(self.config.google_places_query_delay)

        total_places = self.db.get_place_count(
            country_name=country_name, city_name=city_name
        )

        self.file_writer.finalize_city(
            country_name=country_name,
            state_name=state_name,
            city_name=city_name,
            total_places=total_places,
            categories_processed=categories_processed,
        )

        logger.info(f"Completed {city_name}: {total_places} total places")

    # ══════════════════════════════════════════════════════════════
    #  WIKIPEDIA-ONLY ENRICHMENT (standalone, updates DB only)
    # ══════════════════════════════════════════════════════════════

    def run_wikipedia_enrichment(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        batch_size: int = 100,
    ):
        """
        Standalone Wikipedia enrichment for places already in DB
        that are missing Wikipedia summaries.

        Note: This updates the DB only. To regenerate CSV/MD files
        with the new Wikipedia data, use the 'export' commands.
        """
        logger.info(
            f"Starting Wikipedia enrichment "
            f"(country={country_name}, city={city_name})"
        )
        logger.info(
            "Note: This updates DB only. Use 'export --hierarchical' "
            "to regenerate CSV/MD files with new data."
        )

        total_enriched = 0

        while True:
            places = self.db.get_places_without_wikipedia(
                country_name=country_name,
                city_name=city_name,
                limit=batch_size,
            )
            if not places:
                break

            c_name = country_name or places[0].get("country_name", "")
            enriched = self.wiki_client.enrich_places_batch(places, c_name)
            total_enriched += enriched

            logger.info(
                f"  Batch: {enriched}/{len(places)} enriched "
                f"(total: {total_enriched})"
            )

            if enriched == 0:
                logger.info("  No enrichment in last batch, stopping")
                break

        logger.info(
            f"Wikipedia enrichment complete. Total: {total_enriched}"
        )

    # ══════════════════════════════════════════════════════════════
    #  EXPORT FROM DB
    # ══════════════════════════════════════════════════════════════

    def export_to_csv(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        category_group: Optional[str] = None,
        category_name: Optional[str] = None,
        output_path: Optional[str] = None,
        hierarchical: bool = False,
    ) -> str:
        if hierarchical:
            result = self.csv_exporter.export_with_hierarchy(
                country_name=country_name,
                output_base=output_path,
            )
            return result.get("path", "")
        else:
            return self.csv_exporter.export(
                country_name=country_name,
                city_name=city_name,
                category_group=category_group,
                category_name=category_name,
                output_path=output_path,
            )

    def export_summary_report(
        self,
        country_name: Optional[str] = None,
        output_path: Optional[str] = None,
    ) -> str:
        return self.csv_exporter.export_summary_report(
            country_name=country_name,
            output_path=output_path,
        )

    # ── Helpers ───────────────────────────────────────────────────

    def _get_filtered_queries(
        self,
        category_groups: Optional[List[str]] = None,
        category_names: Optional[List[str]] = None,
    ) -> list:
        queries = place_categories.get_all_queries()
        if category_groups:
            gl = [g.lower() for g in category_groups]
            queries = [
                q for q in queries
                if q["category_group"].lower() in gl
            ]
        if category_names:
            nl = [n.lower() for n in category_names]
            queries = [
                q for q in queries
                if q["category_name"].lower() in nl
            ]
        if not queries:
            logger.warning("No matching categories found")
        return queries

    def _log_progress(
        self,
        current_city: int,
        total_cities: int,
        completed: int,
        skipped: int,
        total: int,
    ):
        pct = ((completed + skipped) / total * 100) if total > 0 else 0
        file_stats = self.file_writer.get_output_stats()
        logger.info(
            f"\n--- Progress: {current_city}/{total_cities} cities, "
            f"{completed} done, {skipped} skipped ({pct:.1f}%) ---\n"
            f"    Google API:  {self.google_client.request_count} requests\n"
            f"    Wikipedia:   {self.wiki_client.request_count} requests\n"
            f"    DB places:   {self.db.get_place_count()}\n"
            f"    CSV files:   {file_stats['csv_files']} "
            f"({file_stats['csv_total_size']})\n"
            f"    MD files:    {file_stats['md_files']} "
            f"({file_stats['md_total_size']})"
        )

    def _log_final_summary(
        self, country_name: str, completed: int, skipped: int
    ):
        file_stats = self.file_writer.get_output_stats()
        total_places = self.db.get_place_count(country_name=country_name)
        logger.info(
            f"\n{'='*60}\n"
            f"Pipeline Complete for {country_name}\n"
            f"{'='*60}\n"
            f"  Tasks completed:   {completed}\n"
            f"  Tasks skipped:     {skipped}\n"
            f"  Total places (DB): {total_places}\n"
            f"  Google API calls:  {self.google_client.request_count}\n"
            f"  Wikipedia calls:   {self.wiki_client.request_count}\n"
            f"  CSV files:         {file_stats['csv_files']} "
            f"({file_stats['csv_total_size']})\n"
            f"  MD files:          {file_stats['md_files']} "
            f"({file_stats['md_total_size']})\n"
            f"{'='*60}"
        )

    def get_stats(self) -> dict:
        stats = self.db.get_stats()
        stats["files"] = self.file_writer.get_output_stats()
        return stats

    def print_stats(self):
        stats = self.get_stats()
        print(f"\n{'='*60}")
        print(f"Pipeline Statistics")
        print(f"{'='*60}")
        print(f"  Total places:     {stats['total_places']:,}")
        print(
            f"  With editorial:   "
            f"{stats.get('places_with_editorial', 0):,}"
        )
        print(f"  With Wikipedia:   {stats['places_with_wikipedia']:,}")
        print(f"  Unique cities:    {stats['unique_cities']:,}")
        print(f"  Unique countries: {stats['unique_countries']:,}")

        if stats.get("files"):
            fs = stats["files"]
            print(f"\n  Output Files:")
            print(
                f"    CSV: {fs['csv_files']} files "
                f"({fs['csv_total_size']})"
            )
            print(
                f"    MD:  {fs['md_files']} files "
                f"({fs['md_total_size']})"
            )

        if stats.get("progress"):
            print(f"\n  Progress:")
            for status, count in stats["progress"].items():
                print(f"    {status:15s}: {count:,}")

        if stats.get("by_category"):
            print(f"\n  By Category Group:")
            for cat, count in stats["by_category"].items():
                print(f"    {cat:35s}: {count:,}")

        if stats.get("top_countries"):
            print(f"\n  Top Countries:")
            for country, count in list(
                stats["top_countries"].items()
            )[:10]:
                print(f"    {country:30s}: {count:,}")

        print(f"{'='*60}\n")