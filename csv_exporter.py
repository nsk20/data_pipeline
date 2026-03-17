"""
CSV export module for exporting places data from the database.
Supports filtering by country, city, category group, and category name.
"""
import csv
import os
import logging
from typing import Optional, List
from datetime import datetime

from database import Database

logger = logging.getLogger(__name__)

# Column order for exported CSV files
EXPORT_COLUMNS = [
    "id",
    "google_place_id",
    "name",
    "formatted_address",
    "city_id",
    "city_name",
    "country_name",
    "category_name",
    "category_group",
    "query_used",
    "latitude",
    "longitude",
    "rating",
    "user_ratings_total",
    "types",
    "editorial_summary",
    "opening_hours",
    "wikipedia_summary",
    "wikipedia_language",
    "wikipedia_url",
    "created_at",
    "updated_at",
]


class CSVExporter:
    """Export pipeline results to CSV files."""

    def __init__(self, db: Database, output_dir: str = "exports"):
        self.db = db
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _generate_filename(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        category_group: Optional[str] = None,
        category_name: Optional[str] = None,
        prefix: str = "places"
    ) -> str:
        """Generate a descriptive filename based on filters."""
        parts = [prefix]

        if country_name:
            parts.append(self._sanitize(country_name))
        if city_name:
            parts.append(self._sanitize(city_name))
        if category_group:
            parts.append(self._sanitize(category_group))
        if category_name:
            parts.append(self._sanitize(category_name))

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        parts.append(timestamp)

        filename = "_".join(parts) + ".csv"
        return os.path.join(self.output_dir, filename)

    @staticmethod
    def _sanitize(text: str) -> str:
        """Sanitize text for use in filenames."""
        return (
            text.strip()
            .replace(" ", "_")
            .replace("/", "-")
            .replace("\\", "-")
            .replace("&", "and")
            .replace(",", "")
            .replace("'", "")
            .replace('"', "")
            .lower()
        )

    def export(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        category_group: Optional[str] = None,
        category_name: Optional[str] = None,
        output_path: Optional[str] = None,
        columns: Optional[List[str]] = None
    ) -> str:
        """
        Export places to a CSV file.

        Args:
            country_name: Filter by country (optional)
            city_name: Filter by city (optional)
            category_group: Filter by category group (optional)
            category_name: Filter by category name (optional)
            output_path: Custom output file path (optional, auto-generated if None)
            columns: List of column names to include (optional, all if None)

        Returns:
            Path to the exported CSV file.
        """
        # Determine output path
        if output_path is None:
            output_path = self._generate_filename(
                country_name, city_name, category_group, category_name
            )

        # Determine columns
        if columns is None:
            columns = EXPORT_COLUMNS

        # Fetch data
        logger.info(
            f"Exporting places to CSV "
            f"(country={country_name}, city={city_name}, "
            f"group={category_group}, category={category_name})"
        )

        places = self.db.get_all_places(
            country_name=country_name,
            city_name=city_name,
            category_group=category_group,
            category_name=category_name
        )

        if not places:
            logger.warning("No places found matching the given filters. No CSV created.")
            return ""

        # Write CSV
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=columns,
                extrasaction="ignore",  # Ignore DB columns not in our list
                quoting=csv.QUOTE_MINIMAL
            )
            writer.writeheader()

            for place in places:
                # Clean up any None values for cleaner CSV
                row = {col: place.get(col, "") for col in columns}
                # Replace None with empty string
                row = {k: (v if v is not None else "") for k, v in row.items()}
                writer.writerow(row)

        file_size = os.path.getsize(output_path)
        logger.info(
            f"Exported {len(places)} places to {output_path} "
            f"({self._format_size(file_size)})"
        )

        return output_path

    def export_by_city_split(
        self,
        country_name: str,
        output_dir: Optional[str] = None
    ) -> List[str]:
        """
        Export places split into one CSV per city.

        Args:
            country_name: Country to export
            output_dir: Directory for output files (optional)

        Returns:
            List of created file paths.
        """
        if output_dir is None:
            output_dir = os.path.join(
                self.output_dir,
                self._sanitize(country_name) + "_by_city"
            )
        os.makedirs(output_dir, exist_ok=True)

        # Get all places for the country
        all_places = self.db.get_all_places(country_name=country_name)

        if not all_places:
            logger.warning(f"No places found for {country_name}")
            return []

        # Group by city
        by_city = {}
        for place in all_places:
            city = place.get("city_name", "Unknown")
            if city not in by_city:
                by_city[city] = []
            by_city[city].append(place)

        created_files = []
        for city, places in sorted(by_city.items()):
            filename = f"{self._sanitize(city)}.csv"
            filepath = os.path.join(output_dir, filename)

            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=EXPORT_COLUMNS,
                    extrasaction="ignore",
                    quoting=csv.QUOTE_MINIMAL
                )
                writer.writeheader()
                for place in places:
                    row = {col: place.get(col, "") for col in EXPORT_COLUMNS}
                    row = {k: (v if v is not None else "") for k, v in row.items()}
                    writer.writerow(row)

            created_files.append(filepath)
            logger.debug(f"  Exported {len(places)} places for {city}")

        logger.info(
            f"Exported {len(all_places)} places across {len(created_files)} "
            f"city files in {output_dir}"
        )
        return created_files

    def export_summary_report(
        self,
        country_name: Optional[str] = None,
        output_path: Optional[str] = None
    ) -> str:
        """
        Export a summary report CSV with aggregated counts per city+category.

        Args:
            country_name: Filter by country (optional)
            output_path: Custom output path (optional)

        Returns:
            Path to the summary CSV file.
        """
        if output_path is None:
            parts = ["summary_report"]
            if country_name:
                parts.append(self._sanitize(country_name))
            parts.append(datetime.now().strftime("%Y%m%d_%H%M%S"))
            output_path = os.path.join(self.output_dir, "_".join(parts) + ".csv")

        places = self.db.get_all_places(country_name=country_name)

        if not places:
            logger.warning("No places found for summary report.")
            return ""

        # Aggregate
        summary = {}
        for place in places:
            key = (
                place.get("country_name", ""),
                place.get("city_name", ""),
                place.get("category_group", ""),
                place.get("category_name", "")
            )
            if key not in summary:
                summary[key] = {
                    "country_name": key[0],
                    "city_name": key[1],
                    "category_group": key[2],
                    "category_name": key[3],
                    "place_count": 0,
                    "avg_rating": 0.0,
                    "with_wikipedia": 0,
                    "with_editorial": 0,
                    "total_ratings": 0,
                }
            s = summary[key]
            s["place_count"] += 1
            if place.get("rating"):
                s["avg_rating"] += place["rating"]
                s["total_ratings"] += 1
            if place.get("wikipedia_summary"):
                s["with_wikipedia"] += 1
            if place.get("editorial_summary") and place["editorial_summary"] != "No summary available":
                s["with_editorial"] += 1

        # Calculate averages
        for s in summary.values():
            if s["total_ratings"] > 0:
                s["avg_rating"] = round(s["avg_rating"] / s["total_ratings"], 2)
            else:
                s["avg_rating"] = None
            del s["total_ratings"]

        # Write
        report_columns = [
            "country_name", "city_name", "category_group", "category_name",
            "place_count", "avg_rating", "with_wikipedia", "with_editorial"
        ]
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=report_columns, quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            for row in sorted(summary.values(), key=lambda x: (x["country_name"], x["city_name"])):
                writer.writerow(row)

        logger.info(
            f"Summary report: {len(summary)} rows written to {output_path}"
        )
        return output_path

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format file size for display."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"