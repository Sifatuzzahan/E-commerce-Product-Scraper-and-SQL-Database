# Product Research Tool (Python Web Scraping + SQLite)

A small market-research tool for an online shop owner. It scrapes product data
from a **permitted practice website**, stores it in **SQLite**, and lets you
search, filter, update, delete and analyse the data using SQL. Includes CSV
export and a simple Flask web page (bonus).

## Target source
**Books to Scrape** – https://books.toscrape.com/
This is a practice site built for scraping exercises. The scraper:
- checks `robots.txt` before scraping,
- waits 1 second between requests (rate limiting),
- sends an honest User-Agent,
- retries failed requests (max 3) and never bypasses any access restriction.

## Data collected
Product name, price, availability status, product URL.

## Project structure
```
product-research-tool/
├── scraper.py        # fetching + parsing + saving (error handling, retries)
├── database.py       # SQLite table + all SQL operations
├── main.py           # command-line interface + CSV export
├── app.py            # Flask page (bonus)
├── requirements.txt
├── products.db       # generated database (after running scrape)
└── screenshots/
```

## Installation
Requires Python 3.9+.
```bash
git clone https://github.com/Sifatuzzahan/E-commerce-Product-Scraper-and-SQL-Database.git
cd <your-repo>/product-research-tool
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Dependencies
- `requests` – HTTP requests
- `beautifulsoup4` – HTML parsing
- `flask` – web page (bonus)
- `sqlite3`, `csv`, `argparse` – Python standard library

## How to run
```bash
python main.py init                    # create DB + table
python main.py scrape --limit 50       # scrape (at least 30 records)
python main.py list                    # show all
python main.py search python           # search by name
python main.py price --min 10 --max 20 # filter by price
python main.py extremes                # cheapest + most expensive
python main.py avg                     # average price (SQL AVG)
python main.py add "My Book" 9.99 "http://example.com/x"   # insert
python main.py update 1 --price 12.50  # update
python main.py delete 1                # delete
python main.py export                  # writes products.csv
python app.py                          # web page at http://127.0.0.1:5000
```

## Database design
```sql
CREATE TABLE IF NOT EXISTS products (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    price        REAL NOT NULL CHECK (price >= 0),
    availability TEXT,
    url          TEXT NOT NULL UNIQUE
);
```
`id` is the unique product identifier. `url` is `UNIQUE`, and inserts use
`INSERT OR IGNORE`, so re-running the scraper never saves duplicates.

## Key SQL queries
```sql
-- search by name
SELECT * FROM products WHERE name LIKE '%python%';
-- filter by price
SELECT * FROM products WHERE price BETWEEN 10 AND 20 ORDER BY price;
-- cheapest / most expensive
SELECT * FROM products WHERE price = (SELECT MIN(price) FROM products);
SELECT * FROM products WHERE price = (SELECT MAX(price) FROM products);
-- average price
SELECT AVG(price) FROM products;
-- update / delete
UPDATE products SET price = ? WHERE id = ?;
DELETE FROM products WHERE id = ?;
```
All queries use `?` placeholders (parameterised) to prevent SQL injection.

## Error handling
- Network errors/timeouts/bad status → retried 3 times, then logged and skipped
- Malformed product block → skipped with a warning, scraping continues
- Duplicate products → ignored via UNIQUE constraint
- Invalid input on the Flask page → falls back to defaults
- Database errors → transaction rollback

## Screenshots
![Scraper run](screenshots/01_scraper_run.png)
![All products](screenshots/02_list_all.png)
![Filter by price](screenshots/03_search_by_price.png)
![Cheapest and most expensive](screenshots/04_cheapest_expensive.png)
![Average price](screenshots/05_average_price.png)
![Insert, update, delete](screenshots/06_insert_update_delete.png)
![Duplicate handling](screenshots/07_duplicate_handling.png)
![CSV export](screenshots/08_csv_export.png)
![Flask page](screenshots/09_flask_page.png)
![Flask page (terminal)](screenshots/09_flask_page_cmd.png)
![Flask filter](screenshots/10_flask_filter.png)
![Product link](screenshots/11_read_book_with_link.png)

## Ethics
Only a site that permits automated access is scraped, at a low request rate.
