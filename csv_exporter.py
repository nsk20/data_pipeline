"""
CSV bulk export module for exporting existing DB data to CSV files.
This is used for the 'export' CLI command (post-hoc export).

For real-time parallel writing during pipeline runs, see file_writer.py.
"""
import csv
import os
import logging
from typing import Optional, List
from datetime import datetime

from database import Database
from file_writer import FileWriter, CSV_COLUMNS

logger = logging.getLogger(__name__)


class CSVExporter:
    """Export pipeline results from DB to CSV files."""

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
        prefix: str = "places",
    ) -> str:
        parts = [prefix]
        if country_name:
            parts.append(FileWriter._sanitize(country_name))
        if city_name:
            parts.append(FileWriter._sanitize(city_name))
        if category_group:
            parts.append(FileWriter._sanitize(category_group))
        if category_name:
            parts.append(FileWriter._sanitize(category_name))
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        parts.append(timestamp)
        filename = "_".join(parts) + ".csv"
        return os.path.join(self.output_dir, filename)

    def export(
        self,
        country_name: Optional[str] = None,
        city_name: Optional[str] = None,
        category_group: Optional[str] = None,
        category_name: Optional[str] = None,
        output_path: Optional[str] = None,
        columns: Optional[List[str]] = None,
    ) -> str:
        """Export places to a single CSV file."""
        if output_path is None:
            output_path = self._generate_filename(
                country_name, city_name, category_group, category_name
            )
        if columns is None:
            columns = CSV_COLUMNS

        logger.info(
            f"Exporting places to CSV "
            f"(country={country_name}, city={city_name}, "
            f"group={category_group}, category={category_name})"
        )

        places = self.db.get_all_places(
            country_name=country_name,
            city_name=city_name,
            category_group=category_group,
            category_name=category_name,
        )

        if not places:
            logger.warning("No places found matching filters. No CSV created.")
            return ""

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=columns,
                extrasaction="ignore",
                quoting=csv.QUOTE_MINIMAL,
            )
            writer.writeheader()
            for place in places:
                row = {col: (place.get(col, "") or "") for col in columns}
                writer.writerow(row)

        file_size = os.path.getsize(output_path)
        logger.info(
            f"Exported {len(places)} places to {output_path} "
            f"({FileWriter._format_size(file_size)})"
        )
        return output_path

    def export_with_hierarchy(
        self,
        country_name: Optional[str] = None,
        output_base: Optional[str] = None,
    ) -> dict:
        """
        Export from DB into Country/State/City.csv hierarchy.
        Useful for regenerating the file hierarchy from DB.
        """
        if output_base is None:
            output_base = os.path.join(self.output_dir, "hierarchical")

        places = self.db.get_all_places(country_name=country_name)
        if not places:
            logger.warning("No places found.")
            return {"files": 0, "places": 0}

        # Group by (country, state, city)
        grouped = {}
        for p in places:
            key = (
                p.get("country_name", "Unknown"),
                p.get("state_name", "Unknown") or "Unknown",
                p.get("city_name", "Unknown"),
            )
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(p)

        files_created = 0
        total_written = 0

        for (country, state, city), city_places in sorted(grouped.items()):
            csv_path = os.path.join(
                output_base,
                FileWriter._sanitize(country),
                FileWriter._sanitize(state),
                FileWriter._sanitize(city) + ".csv",
            )
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)

            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=CSV_COLUMNS,
                    extrasaction="ignore",
                    quoting=csv.QUOTE_MINIMAL,
                )
                writer.writeheader()
                for place in city_places:
                    row = {col: (place.get(col, "") or "") for col in CSV_COLUMNS}
                    writer.writerow(row)

            files_created += 1
            total_written += len(city_places)

        logger.info(
            f"Hierarchical export: {total_written} places in "
            f"{files_created} files under {output_base}"
        )
        return {"files": files_created, "places": total_written, "path": output_base}

    def export_summary_report(
        self,
        country_name: Optional[str] = None,
        output_path: Optional[str] = None,
    ) -> str:
        """Export a summary report CSV with aggregated counts."""
        if output_path is None:
            parts = ["summary_report"]
            if country_name:
                parts.append(FileWriter._sanitize(country_name))
            parts.append(datetime.now().strftime("%Y%m%d_%H%M%S"))
            output_path = os.path.join(self.output_dir, "_".join(parts) + ".csv")

        places = self.db.get_all_places(country_name=country_name)
        if not places:
            logger.warning("No places found for summary report.")
            return ""

        summary = {}
        for place in places:
            key = (
                place.get("country_name", ""),
                place.get("state_name", ""),
                place.get("city_name", ""),
                place.get("category_group", ""),
                place.get("category_name", ""),
            )
            if key not in summary:
                summary[key] = {
                    "country_name": key[0],
                    "state_name": key[1],
                    "city_name": key[2],
                    "category_group": key[3],
                    "category_name": key[4],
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
            if (
                place.get("editorial_summary")
                and place["editorial_summary"] != "No summary available"
            ):
                s["with_editorial"] += 1

        for s in summary.values():
            if s["total_ratings"] > 0:
                s["avg_rating"] = round(s["avg_rating"] / s["total_ratings"], 2)
            else:
                s["avg_rating"] = None
            del s["total_ratings"]

        report_columns = [
            "country_name", "state_name", "city_name",
            "category_group", "category_name",
            "place_count", "avg_rating", "with_wikipedia", "with_editorial",
        ]

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=report_columns, quoting=csv.QUOTE_MINIMAL
            )
            writer.writeheader()
            for row in sorted(
                summary.values(),
                key=lambda x: (x["country_name"], x["state_name"], x["city_name"]),
            ):
                writer.writerow(row)

        logger.info(f"Summary report: {len(summary)} rows written to {output_path}")
        return output_path