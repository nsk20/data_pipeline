"""
Command-line interface for the City Places Pipeline.
"""
import argparse
import logging
import sys
import os

from config import PipelineConfig
from pipeline import CityPlacesPipeline
import place_categories


def setup_logging(level: str = "INFO", log_file: str = "pipeline.log"):
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    console_fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S"
    )
    file_fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    root_logger.handlers.clear()

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(numeric_level)
    ch.setFormatter(console_fmt)
    root_logger.addHandler(ch)

    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(file_fmt)
    root_logger.addHandler(fh)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="city-places-pipeline",
        description=(
            "Discover popular places in cities using Google Places API "
            "and Wikipedia. Writes to DB + CSV + Markdown in parallel."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run for all cities in Germany (writes DB + CSV + MD in parallel)
  python main.py run --country Germany

  # Run for a specific city
  python main.py run --country Germany --city Berlin

  # Disable file output (DB only)
  python main.py run --country Germany --city Berlin --no-csv --no-md

  # Specific categories
  python main.py run --country Germany --city Munich \\
      --groups "Cultural Heritage" "Nature & Outdoors"

  # Wikipedia enrichment only (updates DB + MD)
  python main.py enrich-wiki --country Germany

  # Export from DB to hierarchical CSV (Country/State/City.csv)
  python main.py export --country Germany --hierarchical

  # Export flat CSV
  python main.py export --country Germany --city Berlin -o berlin.csv

  # Summary report
  python main.py export-summary --country Germany

  # Stats / listing
  python main.py stats
  python main.py list-countries
  python main.py list-cities --country Germany
  python main.py list-categories

Output structure:
  output/
  ├── csv/
  │   └── Germany/
  │       └── North_Rhine-Westphalia/
  │           ├── Aachen.csv
  │           ├── Bonn.csv
  │           └── Cologne.csv
  └── markdown/
      └── Germany/
          └── North_Rhine-Westphalia/
              ├── Aachen.md
              ├── Bonn.md
              └── Cologne.md
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # ── run ───────────────────────────────────────────────────────
    run_p = subparsers.add_parser("run", help="Run the pipeline")
    run_p.add_argument("--country", required=True, help="Country name")
    run_p.add_argument("--city", default=None, help="Specific city (optional)")
    run_p.add_argument(
        "--groups", nargs="+", default=None,
        help="Category groups to process",
    )
    run_p.add_argument(
        "--categories", nargs="+", default=None,
        help="Specific category names",
    )
    run_p.add_argument("--no-wiki", action="store_true", help="Skip Wikipedia")
    run_p.add_argument(
        "--no-skip", action="store_true", help="Re-run completed tasks"
    )
    run_p.add_argument(
        "--no-csv", action="store_true",
        help="Disable parallel CSV file writing",
    )
    run_p.add_argument(
        "--no-md", action="store_true",
        help="Disable parallel Markdown file writing",
    )
    run_p.add_argument("--api-key", default=None, help="Google API key")
    run_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")
    run_p.add_argument("--db", default="city_places.db", help="Database path")
    run_p.add_argument(
        "--output-dir", default="output", help="Base output directory"
    )

    # ── export ────────────────────────────────────────────────────
    exp_p = subparsers.add_parser("export", help="Export DB to CSV")
    exp_p.add_argument("--country", default=None, help="Filter by country")
    exp_p.add_argument("--city", default=None, help="Filter by city")
    exp_p.add_argument("--group", default=None, help="Filter by category group")
    exp_p.add_argument("--category", default=None, help="Filter by category")
    exp_p.add_argument("-o", "--output", default=None, help="Output path")
    exp_p.add_argument(
        "--hierarchical", action="store_true",
        help="Export as Country/State/City.csv hierarchy",
    )
    exp_p.add_argument("--db", default="city_places.db", help="Database path")
    exp_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")
    exp_p.add_argument("--export-dir", default="exports", help="Export dir")

    # ── export-summary ────────────────────────────────────────────
    sum_p = subparsers.add_parser("export-summary", help="Export summary CSV")
    sum_p.add_argument("--country", default=None, help="Filter by country")
    sum_p.add_argument("-o", "--output", default=None, help="Output path")
    sum_p.add_argument("--db", default="city_places.db", help="Database path")
    sum_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")
    sum_p.add_argument("--export-dir", default="exports", help="Export dir")

    # ── enrich-wiki ───────────────────────────────────────────────
    wiki_p = subparsers.add_parser("enrich-wiki", help="Wikipedia enrichment")
    wiki_p.add_argument("--country", default=None, help="Filter by country")
    wiki_p.add_argument("--city", default=None, help="Filter by city")
    wiki_p.add_argument("--batch-size", type=int, default=100, help="Batch size")
    wiki_p.add_argument("--db", default="city_places.db", help="Database path")
    wiki_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")
    wiki_p.add_argument(
        "--output-dir", default="output", help="Base output directory"
    )

    # ── stats ─────────────────────────────────────────────────────
    st_p = subparsers.add_parser("stats", help="Show statistics")
    st_p.add_argument("--db", default="city_places.db", help="Database path")
    st_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")
    st_p.add_argument("--output-dir", default="output", help="Base output dir")

    # ── list-countries ────────────────────────────────────────────
    lc_p = subparsers.add_parser("list-countries", help="List countries")
    lc_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")

    # ── list-cities ───────────────────────────────────────────────
    lci_p = subparsers.add_parser("list-cities", help="List cities")
    lci_p.add_argument("--country", required=True, help="Country name")
    lci_p.add_argument("--csv", default="cities.csv", help="Cities CSV path")

    # ── list-categories ───────────────────────────────────────────
    subparsers.add_parser("list-categories", help="List categories")

    # ── Global ────────────────────────────────────────────────────
    parser.add_argument(
        "--log-level", default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    parser.add_argument("--log-file", default="pipeline.log")

    return parser


def main():
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    setup_logging(
        level=getattr(args, "log_level", "INFO") or "INFO",
        log_file=getattr(args, "log_file", "pipeline.log") or "pipeline.log",
    )
    logger = logging.getLogger(__name__)

    # ── list-categories ───────────────────────────────────────────
    if args.command == "list-categories":
        print(
            f"\nAvailable Place Categories "
            f"({place_categories.get_query_count()} total):"
        )
        print(f"{'='*60}")
        for group in place_categories.get_all_category_groups():
            queries = place_categories.get_queries_by_group(group)
            print(f"\n  {group} ({len(queries)} queries):")
            for q in queries:
                print(f"    • {q['category_name']}")
                print(f'      Query: "{q["query"]}"')
        print()
        return

    # ── Build config ──────────────────────────────────────────────
    config = PipelineConfig()

    if hasattr(args, "csv") and args.csv:
        config.cities_csv_path = args.csv
    if hasattr(args, "db") and args.db:
        config.database_path = args.db
    if hasattr(args, "api_key") and args.api_key:
        config.google_api_key = args.api_key
    if hasattr(args, "output_dir") and args.output_dir:
        config.output_base_dir = args.output_dir
    if hasattr(args, "export_dir") and args.export_dir:
        config.export_dir = args.export_dir

    # Handle --no-csv / --no-md flags
    if hasattr(args, "no_csv") and args.no_csv:
        config.write_csv = False
    if hasattr(args, "no_md") and args.no_md:
        config.write_markdown = False

    # ── list-countries ────────────────────────────────────────────
    if args.command == "list-countries":
        pipeline = CityPlacesPipeline(config)
        countries = pipeline.get_available_countries()
        print(f"\nAvailable Countries ({len(countries)}):")
        for c in countries:
            print(f"  • {c}")
        print()
        return

    # ── list-cities ───────────────────────────────────────────────
    if args.command == "list-cities":
        pipeline = CityPlacesPipeline(config)
        cities = pipeline.get_available_cities(args.country)
        print(f"\nCities in {args.country} ({len(cities)}):")
        for c in cities:
            print(f"  • {c}")
        print()
        return

    # ── stats ─────────────────────────────────────────────────────
    if args.command == "stats":
        pipeline = CityPlacesPipeline(config)
        pipeline.print_stats()
        return

    # ── export ────────────────────────────────────────────────────
    if args.command == "export":
        pipeline = CityPlacesPipeline(config)
        if args.hierarchical:
            result = pipeline.export_to_csv(
                country_name=args.country,
                hierarchical=True,
                output_path=args.output,
            )
        else:
            result = pipeline.export_to_csv(
                country_name=args.country,
                city_name=args.city,
                category_group=args.group,
                category_name=args.category,
                output_path=args.output,
            )
        if result:
            print(f"\n✓ Exported to: {result}\n")
        else:
            print("\n✗ No data to export.\n")
        return

    # ── export-summary ────────────────────────────────────────────
    if args.command == "export-summary":
        pipeline = CityPlacesPipeline(config)
        result = pipeline.export_summary_report(
            country_name=args.country, output_path=args.output
        )
        if result:
            print(f"\n✓ Summary report: {result}\n")
        else:
            print("\n✗ No data for summary.\n")
        return

    # ── run ───────────────────────────────────────────────────────
    if args.command == "run":
        try:
            config.validate()
        except ValueError as e:
            logger.error(str(e))
            sys.exit(1)

        pipeline = CityPlacesPipeline(config)

        logger.info("Running Google Places API health check...")
        if not pipeline.google_client.health_check():
            logger.error("Health check failed. Check your API key.")
            sys.exit(1)
        logger.info("Health check passed!")

        if args.city:
            pipeline.run_for_city(
                country_name=args.country,
                city_name=args.city,
                category_groups=args.groups,
                category_names=args.categories,
                skip_completed=not args.no_skip,
                enrich_wikipedia=not args.no_wiki,
            )
        else:
            pipeline.run_for_country(
                country_name=args.country,
                category_groups=args.groups,
                category_names=args.categories,
                skip_completed=not args.no_skip,
                enrich_wikipedia=not args.no_wiki,
            )

        pipeline.print_stats()
        return

    # ── enrich-wiki ───────────────────────────────────────────────
    if args.command == "enrich-wiki":
        pipeline = CityPlacesPipeline(config)
        pipeline.run_wikipedia_enrichment(
            country_name=args.country,
            city_name=args.city,
            batch_size=args.batch_size,
        )
        return


if __name__ == "__main__":
    main()