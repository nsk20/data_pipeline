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
    """Configure logging for the pipeline."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    console_fmt = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%H:%M:%S'
    )
    file_fmt = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)

    # Clear existing handlers to avoid duplicates on re-runs
    root_logger.handlers.clear()

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(console_fmt)
    root_logger.addHandler(console_handler)

    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_fmt)
    root_logger.addHandler(file_handler)


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog='city-places-pipeline',
        description='Discover popular places in cities using Google Places API and Wikipedia',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run for all cities in Germany (stores in DB)
  python main.py run --country Germany

  # Run for a specific city and also export CSV
  python main.py run --country Germany --city Berlin --export-csv

  # Run only specific category groups
  python main.py run --country Germany --city Munich --groups "Cultural Heritage" "Nature & Outdoors"

  # Run only specific categories with CSV export
  python main.py run --country Japan --city Tokyo --categories "Museums & Galleries" --export-csv

  # Run Wikipedia enrichment only
  python main.py enrich-wiki --country Germany

  # Export existing DB data to CSV
  python main.py export --country Germany
  python main.py export --country Germany --city Berlin
  python main.py export --country Germany --split-by-city
  python main.py export --country Germany --output ./my_export.csv

  # Export summary report
  python main.py export-summary --country Germany

  # Show statistics
  python main.py stats

  # List available data
  python main.py list-countries
  python main.py list-cities --country Germany
  python main.py list-categories
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to run')

    # ── run command ───────────────────────────────────────────────
    run_parser = subparsers.add_parser('run', help='Run the pipeline')
    run_parser.add_argument(
        '--country', required=True,
        help='Country name to process'
    )
    run_parser.add_argument(
        '--city', default=None,
        help='Specific city to process (default: all cities in country)'
    )
    run_parser.add_argument(
        '--groups', nargs='+', default=None,
        help='Category groups to process (e.g., "Cultural Heritage" "Nature & Outdoors")'
    )
    run_parser.add_argument(
        '--categories', nargs='+', default=None,
        help='Specific category names to process'
    )
    run_parser.add_argument(
        '--no-wiki', action='store_true',
        help='Skip Wikipedia enrichment'
    )
    run_parser.add_argument(
        '--no-skip', action='store_true',
        help='Do not skip already completed tasks (re-run everything)'
    )
    run_parser.add_argument(
        '--export-csv', action='store_true',
        help='Export results to CSV after pipeline run'
    )
    run_parser.add_argument(
        '--api-key', default=None,
        help='Google Places API key (overrides env variable)'
    )
    run_parser.add_argument(
        '--csv', default='cities.csv',
        help='Path to cities CSV file (default: cities.csv)'
    )
    run_parser.add_argument(
        '--db', default='city_places.db',
        help='Path to SQLite database (default: city_places.db)'
    )
    run_parser.add_argument(
        '--export-dir', default='exports',
        help='Directory for CSV exports (default: exports)'
    )

    # ── export command ────────────────────────────────────────────
    export_parser = subparsers.add_parser(
        'export',
        help='Export places from DB to CSV'
    )
    export_parser.add_argument('--country', default=None, help='Filter by country')
    export_parser.add_argument('--city', default=None, help='Filter by city')
    export_parser.add_argument('--group', default=None, help='Filter by category group')
    export_parser.add_argument('--category', default=None, help='Filter by category name')
    export_parser.add_argument(
        '--output', '-o', default=None,
        help='Output file path (auto-generated if not specified)'
    )
    export_parser.add_argument(
        '--split-by-city', action='store_true',
        help='Create one CSV per city (requires --country)'
    )
    export_parser.add_argument('--db', default='city_places.db', help='Database path')
    export_parser.add_argument('--csv', default='cities.csv', help='Cities CSV path')
    export_parser.add_argument(
        '--export-dir', default='exports',
        help='Directory for CSV exports (default: exports)'
    )

    # ── export-summary command ────────────────────────────────────
    summary_parser = subparsers.add_parser(
        'export-summary',
        help='Export a summary report CSV with aggregated counts'
    )
    summary_parser.add_argument('--country', default=None, help='Filter by country')
    summary_parser.add_argument(
        '--output', '-o', default=None,
        help='Output file path'
    )
    summary_parser.add_argument('--db', default='city_places.db', help='Database path')
    summary_parser.add_argument('--csv', default='cities.csv', help='Cities CSV path')
    summary_parser.add_argument(
        '--export-dir', default='exports',
        help='Directory for CSV exports (default: exports)'
    )

    # ── enrich-wiki command ───────────────────────────────────────
    wiki_parser = subparsers.add_parser(
        'enrich-wiki',
        help='Run Wikipedia enrichment for existing places'
    )
    wiki_parser.add_argument('--country', default=None, help='Filter by country')
    wiki_parser.add_argument('--city', default=None, help='Filter by city')
    wiki_parser.add_argument(
        '--batch-size', type=int, default=100,
        help='Batch size for processing'
    )
    wiki_parser.add_argument('--db', default='city_places.db', help='Database path')
    wiki_parser.add_argument('--csv', default='cities.csv', help='Cities CSV path')

    # ── stats command ─────────────────────────────────────────────
    stats_parser = subparsers.add_parser('stats', help='Show pipeline statistics')
    stats_parser.add_argument('--db', default='city_places.db', help='Database path')
    stats_parser.add_argument('--csv', default='cities.csv', help='Cities CSV path')

    # ── list-countries command ────────────────────────────────────
    list_countries_parser = subparsers.add_parser(
        'list-countries', help='List available countries in CSV'
    )
    list_countries_parser.add_argument(
        '--csv', default='cities.csv', help='Cities CSV path'
    )

    # ── list-cities command ───────────────────────────────────────
    list_cities_parser = subparsers.add_parser(
        'list-cities', help='List cities in a country'
    )
    list_cities_parser.add_argument(
        '--country', required=True, help='Country name'
    )
    list_cities_parser.add_argument(
        '--csv', default='cities.csv', help='Cities CSV path'
    )

    # ── list-categories command ───────────────────────────────────
    subparsers.add_parser(
        'list-categories', help='List all place categories'
    )

    # ── Global options ────────────────────────────────────────────
    parser.add_argument(
        '--log-level', default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level'
    )
    parser.add_argument(
        '--log-file', default='pipeline.log',
        help='Log file path'
    )

    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Setup logging
    setup_logging(
        level=getattr(args, 'log_level', 'INFO') or 'INFO',
        log_file=getattr(args, 'log_file', 'pipeline.log') or 'pipeline.log'
    )

    logger = logging.getLogger(__name__)

    # ── Handle list-categories (no config needed) ─────────────────
    if args.command == 'list-categories':
        print(f"\nAvailable Place Categories ({place_categories.get_query_count()} total):")
        print(f"{'='*60}")
        for group in place_categories.get_all_category_groups():
            queries = place_categories.get_queries_by_group(group)
            print(f"\n  {group} ({len(queries)} queries):")
            for q in queries:
                print(f"    • {q['category_name']}")
                print(f"      Query: \"{q['query']}\"")
        print()
        return

    # ── Build config ──────────────────────────────────────────────
    config = PipelineConfig()

    if hasattr(args, 'csv') and args.csv:
        config.cities_csv_path = args.csv
    if hasattr(args, 'db') and args.db:
        config.database_path = args.db
    if hasattr(args, 'api_key') and args.api_key:
        config.google_api_key = args.api_key
    if hasattr(args, 'export_dir') and args.export_dir:
        config.export_dir = args.export_dir

    # ── Handle list-countries ─────────────────────────────────────
    if args.command == 'list-countries':
        pipeline = CityPlacesPipeline(config)
        countries = pipeline.get_available_countries()
        print(f"\nAvailable Countries ({len(countries)}):")
        for c in countries:
            print(f"  • {c}")
        print()
        return

    # ── Handle list-cities ────────────────────────────────────────
    if args.command == 'list-cities':
        pipeline = CityPlacesPipeline(config)
        cities = pipeline.get_available_cities(args.country)
        print(f"\nCities in {args.country} ({len(cities)}):")
        for c in cities:
            print(f"  • {c}")
        print()
        return

    # ── Handle stats ──────────────────────────────────────────────
    if args.command == 'stats':
        pipeline = CityPlacesPipeline(config)
        pipeline.print_stats()
        return

    # ── Handle export ─────────────────────────────────────────────
    if args.command == 'export':
        pipeline = CityPlacesPipeline(config)

        if args.split_by_city:
            if not args.country:
                logger.error("--split-by-city requires --country")
                sys.exit(1)
            result = pipeline.export_to_csv(
                country_name=args.country,
                split_by_city=True,
                output_path=args.output
            )
        else:
            result = pipeline.export_to_csv(
                country_name=args.country,
                city_name=args.city,
                category_group=args.group,
                category_name=args.category,
                output_path=args.output
            )

        if result:
            print(f"\n✓ Exported to: {result}\n")
        else:
            print("\n✗ No data to export.\n")
        return

    # ── Handle export-summary ─────────────────────────────────────
    if args.command == 'export-summary':
        pipeline = CityPlacesPipeline(config)
        result = pipeline.export_summary_report(
            country_name=args.country,
            output_path=args.output
        )
        if result:
            print(f"\n✓ Summary report exported to: {result}\n")
        else:
            print("\n✗ No data for summary report.\n")
        return

    # ── Handle run ────────────────────────────────────────────────
    if args.command == 'run':
        # Validate config
        try:
            config.validate()
        except ValueError as e:
            logger.error(str(e))
            sys.exit(1)

        pipeline = CityPlacesPipeline(config)

        # Health check
        logger.info("Running Google Places API health check...")
        if not pipeline.google_client.health_check():
            logger.error("Google Places API health check failed. Check your API key.")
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
                export_csv=args.export_csv
            )
        else:
            pipeline.run_for_country(
                country_name=args.country,
                category_groups=args.groups,
                category_names=args.categories,
                skip_completed=not args.no_skip,
                enrich_wikipedia=not args.no_wiki,
                export_csv=args.export_csv
            )

        # Print final stats
        pipeline.print_stats()
        return

    # ── Handle enrich-wiki ────────────────────────────────────────
    if args.command == 'enrich-wiki':
        pipeline = CityPlacesPipeline(config)
        pipeline.run_wikipedia_enrichment(
            country_name=args.country,
            city_name=args.city,
            batch_size=args.batch_size
        )
        return


if __name__ == '__main__':
    main()