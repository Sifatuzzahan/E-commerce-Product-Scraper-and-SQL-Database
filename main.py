"""Command-line interface for the product research tool."""
import argparse
import csv

import database
import scraper


def show(rows):
    if not rows:
        print("No records found.")
        return
    print(f"{'ID':<4} {'Price':>8}  {'Availability':<10} Name")
    print("-" * 70)
    for r in rows:
        print(f"{r['id']:<4} {r['price']:>8.2f}  {r['availability']:<10} {r['name']}")
    print(f"\n{len(rows)} record(s)")


def export_csv(path="products.csv"):
    rows = database.get_all()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "price", "availability", "url"])
        for r in rows:
            w.writerow([r["id"], r["name"], r["price"], r["availability"], r["url"]])
    print(f"Exported {len(rows)} records to {path}")


def main():
    p = argparse.ArgumentParser(description="Product research tool")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="create the database table")
    s = sub.add_parser("scrape", help="scrape products into the database")
    s.add_argument("--limit", type=int, default=50)
    sub.add_parser("list", help="list all products")
    s = sub.add_parser("search", help="search by name")
    s.add_argument("keyword")
    s = sub.add_parser("price", help="filter by price range")
    s.add_argument("--min", type=float, default=0)
    s.add_argument("--max", type=float, default=1e9)
    sub.add_parser("extremes", help="cheapest and most expensive products")
    sub.add_parser("avg", help="average price (SQL AVG)")
    s = sub.add_parser("add", help="insert a product manually")
    s.add_argument("name"); s.add_argument("price", type=float)
    s.add_argument("url"); s.add_argument("--availability", default="In stock")
    s = sub.add_parser("update", help="update a product by id")
    s.add_argument("id", type=int)
    s.add_argument("--name"); s.add_argument("--price", type=float)
    s.add_argument("--availability")
    s = sub.add_parser("delete", help="delete a product by id")
    s.add_argument("id", type=int)
    s = sub.add_parser("export", help="export to CSV")
    s.add_argument("--path", default="products.csv")

    a = p.parse_args()
    database.init_db()

    if a.cmd == "init":
        print("Database ready.")
    elif a.cmd == "scrape":
        scraper.scrape(a.limit)
        print("Total in DB:", database.count_products())
    elif a.cmd == "list":
        show(database.get_all())
    elif a.cmd == "search":
        show(database.search_by_name(a.keyword))
    elif a.cmd == "price":
        show(database.filter_by_price(a.min, a.max))
    elif a.cmd == "extremes":
        print("Cheapest:");        show(database.cheapest())
        print("\nMost expensive:"); show(database.most_expensive())
    elif a.cmd == "avg":
        avg = database.average_price()
        print("No data." if avg is None else f"Average price: £{avg:.2f}")
    elif a.cmd == "add":
        ok = database.insert_product(a.name, a.price, a.availability, a.url)
        print("Inserted." if ok else "Duplicate URL - not inserted.")
    elif a.cmd == "update":
        ok = database.update_product(a.id, a.name, a.price, a.availability)
        print("Updated." if ok else "Nothing updated (id not found or no fields given).")
    elif a.cmd == "delete":
        print("Deleted." if database.delete_product(a.id) else "ID not found.")
    elif a.cmd == "export":
        export_csv(a.path)


if __name__ == "__main__":
    main()
