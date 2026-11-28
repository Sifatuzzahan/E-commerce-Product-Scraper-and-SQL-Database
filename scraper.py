"""Polite scraper for Books to Scrape (https://books.toscrape.com/),
a practice site that explicitly allows scraping."""
import re
import time
import logging
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

import database

BASE_URL = "https://books.toscrape.com/"
HEADERS = {"User-Agent": "StudentProductResearchBot/1.0 (educational project)"}
DELAY_SECONDS = 1.0     # rate limit: 1 request per second
MAX_RETRIES = 3
TIMEOUT = 10

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)


def allowed_by_robots(url=BASE_URL):
    """Check robots.txt. If it can't be read, we continue only for this known practice site."""
    rp = RobotFileParser(urljoin(BASE_URL, "robots.txt"))
    try:
        rp.read()
        return rp.can_fetch(HEADERS["User-Agent"], url)
    except Exception as exc:
        log.warning("Could not read robots.txt (%s); continuing for practice site.", exc)
        return True


def fetch(url):
    """GET with retries. Returns HTML text or None on failure."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp.text
        except requests.RequestException as exc:
            log.warning("Attempt %d/%d failed for %s: %s", attempt, MAX_RETRIES, url, exc)
            time.sleep(DELAY_SECONDS * attempt)
    log.error("Giving up on %s", url)
    return None


def parse_price(text):
    """'£51.77' -> 51.77"""
    cleaned = re.sub(r"[^\d.]", "", text)
    return float(cleaned)


def parse_page(html, page_url):
    """Extract products from one listing page. Bad items are skipped, not fatal."""
    soup = BeautifulSoup(html, "html.parser")
    products = []
    for item in soup.select("article.product_pod"):
        try:
            link = item.select_one("h3 a")
            name = link["title"].strip()
            url = urljoin(page_url, link["href"])
            price = parse_price(item.select_one("p.price_color").get_text())
            availability = item.select_one("p.availability").get_text(strip=True)
            products.append({"name": name, "price": price,
                             "availability": availability, "url": url})
        except (AttributeError, KeyError, ValueError, TypeError) as exc:
            log.warning("Skipping malformed product: %s", exc)
    return products


def next_page_url(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    nxt = soup.select_one("li.next a")
    return urljoin(page_url, nxt["href"]) if nxt else None


def scrape(limit=50):
    """Scrape up to `limit` products and store them. Returns (inserted, duplicates)."""
    if not allowed_by_robots():
        log.error("robots.txt disallows scraping. Stopping.")
        return 0, 0

    database.init_db()
    inserted = duplicates = seen = 0
    url = BASE_URL

    while url and seen < limit:
        log.info("Fetching %s", url)
        html = fetch(url)
        if html is None:
            break  # failure already logged; keep what we saved so far
        for p in parse_page(html, url):
            if seen >= limit:
                break
            seen += 1
            if database.insert_product(**p):
                inserted += 1
            else:
                duplicates += 1
        url = next_page_url(html, url)
        time.sleep(DELAY_SECONDS)  # be polite

    log.info("Done. Inserted=%d, duplicates skipped=%d", inserted, duplicates)
    return inserted, duplicates


if __name__ == "__main__":
    scrape()
