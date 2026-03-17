# City Places Data Pipeline

A comprehensive data pipeline that discovers popular places in cities worldwide
using Google Places API and enriches place data with Wikipedia descriptions.

## Features

- **Google Places API Integration**: Searches for places across 30+ categories
- **Wikipedia Enrichment**: Fetches descriptions in English with automatic fallback to local languages
- **Resumable Pipeline**: Tracks progress per city+category; safely resume interrupted runs
- **SQLite Database**: Stores all results locally with proper indexing
- **Flexible Filtering**: Run by country, city, category group, or specific categories
- **Deduplication**: Prevents duplicate place entries across runs
- **Wikipedia Caching**: Avoids redundant Wikipedia API calls
- **Comprehensive Logging**: Console + file logging with configurable levels

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### Database Schema: places table

| Column | Type | Description |
| :--- | :--- | :--- |
| **id** | INTEGER | Auto-increment primary key |
| **google_place_id** | TEXT | Google's unique place ID |
| **name** | TEXT | Place display name |
| **formatted_address** | TEXT | Full address |
| **city_id** | INTEGER | City ID from CSV |
| **city_name** | TEXT | City name |
| **country_name** | TEXT | Country name |
| **category_name** | TEXT | Category (e.g., "Museums & Galleries") |
| **category_group** | TEXT | Category group (e.g., "Cultural Heritage") |
| **query_used** | TEXT | The full search query used |
| **latitude** | REAL | Latitude |
| **longitude** | REAL | Longitude |
| **rating** | REAL | Google rating |
| **user_ratings_total** | INTEGER | Number of ratings |
| **types** | TEXT | JSON array of Google place types |
| **wikipedia_summary** | TEXT | Wikipedia introduction text |
| **wikipedia_language** | TEXT | Language of Wikipedia article |
| **wikipedia_url** | TEXT | Wikipedia article URL |
| **created_at** | TEXT | Timestamp |
| **updated_at** | TEXT | Timestamp |


pipeline_progress table
Tracks which city+category combinations have been processed.

wikipedia_cache table
Caches Wikipedia lookups to avoid redundant API calls.


# Architecture
                         ┌──────────────────────────────────┐
                         │          CLI (cli.py)            │
                         │  Parse args → Configure → Run    │
                         └──────────────┬───────────────────┘
                                        │
                         ┌──────────────▼───────────────────┐
                         │      Pipeline (pipeline.py)      │
                         │  For each city+category:         │
                         └──┬──────────┬──────────┬─────────┘
                            │          │          │
              ┌─────────────▼──┐   ┌───▼───┐   ┌──▼───────────┐
              │ Google Places  │   │  DB   │   │ File Writer  │
              │   Client       │   │SQLite │   │ (file_writer)│
              │                │   │       │   │              │
              │ → search       │   │→write │   │ → CSV append │
              │ → paginate     │   │→track │   │ → MD append  │
              │ → parse        │   │→cache │   │              │
              └───────┬────────┘   └───┬───┘   └──┬───────┬───┘
                      │                │          │       │
                      │           ┌────▼────┐     │       │
                      │           │Wikipedia│     │       │
                      │           │ Client  │─────┘       │
                      │           │         │  (writes    │
                      │           │→ EN     │   to DB +   │
                      │           │→ local  │   MD in     │
                      │           │→ cache  │   parallel) │
                      │           └─────────┘             │
                      │                                   │
                      ▼                                   ▼
            ┌─────────────────┐              ┌────────────────────┐
            │  API Response   │              │   output/          │
            │  (JSON)         │              │   ├── csv/         │
            │                 │              │   │   └── Country/ │
            │  places.id      │              │   │       └── State│
            │  displayName    │              │   │           └── C│
            │  editorial...   │              │   └── markdown/    │
            │  openingHours   │              │       └── Country/ │
            └─────────────────┘              │           └── State│
                                             │               └── C│
                                             └────────────────────┘

DATA FLOW (per city+category):
  1. Google API  →  List[Place]
  2. List[Place] →  DB (INSERT)          ← simultaneous
  3. List[Place] →  CSV (APPEND)         ← simultaneous
  4. List[Place] →  MD  (APPEND)         ← simultaneous
  5. Wikipedia   →  DB (UPDATE)          ← simultaneous
  6. Wikipedia   →  MD (APPEND section)  ← simultaneous


## 💰 API Cost Considerations

> [!CAUTION]
> **Google Places Text Search (New)** is billed per request. High-volume runs can incur significant costs.

* **Estimated Volume:** Each `city` × `category` = **1–3 API requests** (due to pagination).
* **The Math:** 150,000 cities × 30 categories = **up to 4.5M – 13.5M requests** if running a full global dataset.
* **Recommendation:** Always start with a single city or small region to test your filters and data quality before scaling to an entire country.

---

## 💡 Pro Tips

* **Start Small:** Run a pilot test with one city first to verify the output.
* **Use Category Filters:** Don't run all 30 categories if you only need a specific subset.
* **Resume Safely:** The pipeline tracks progress in the database—you can stop and restart at any time without duplicating API calls.
* **Monitor Costs:** Keep your Google Cloud billing dashboard open and set up **billing alerts**.
* **Separate Concerns:** * Run Google Places first: `python main.py --no-wiki`
    * Enrich with Wikipedia later: `python main.py --enrich-wiki`


---

## ⚙️ How It Works

### 🔄 Data Flow

1.  **CSV Source:** Load from the 150K cities dataset.
2.  **Filtering:** Filter by country or specific city via CLI flags.
3.  **City Loop:** For each city:
    * **Category Loop:** For each of the 30 categories:
        * **Google Places API:** Search for `"{category} in {city}, {country}"`.
        * **Pagination:** Automatically handle tokens to get up to 60 results.
        * **Storage:** Save unique places to SQLite (deduplicated).
4.  **Enrichment:**
    * **Wikipedia API:** Fetch summaries for saved places.
    * **Fallback Logic:** Try English first, then fall back to the local language.
    * **Update:** Store the summary, URL, and language back into the database.
5.  **Tracking:** Mark the city/category pair as "Complete" to allow for resumability.

---

### 🧠 Key Design Decisions

* **SQLite over PostgreSQL:** Chosen for zero-config portability; it’s more than capable of handling several million rows for this specific workload.
* **Progress Tracking:** Every `city + category` combination is tracked in a metadata table. If the script crashes or you stop it, it picks up exactly where it left off.
* **Wikipedia Caching:** The pipeline checks if a place already has a summary before calling the Wikipedia API, saving time and bandwidth.
* **Configurable Language Fallback:** Uses a mapping (e.g., `FR -> fr`, `DE -> de`) to ensure descriptions are culturally and linguistically relevant.
* **Smart Deduplication:** Primary keys are a composite of `google_place_id`, `city_id`, and `category_name`. This allows a "Park" to exist in both "Nature" and "Attractions" without data corruption.
* **Batch Processing:** Processes cities sequentially with configurable `sleep` delays to stay within Google’s rate limits and avoid account flags.