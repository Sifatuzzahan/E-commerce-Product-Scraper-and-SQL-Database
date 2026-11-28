"""Simple Flask page to display products (bonus)."""
from flask import Flask, request, render_template_string

import database

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Product Research</title>
<style>
 body{font-family:sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem}
 table{border-collapse:collapse;width:100%} th,td{border:1px solid #ccc;padding:6px 10px;text-align:left}
 th{background:#f0f0f0} .stats{margin:1rem 0;padding:.8rem;background:#eef6ff;border-radius:6px}
</style>
<h1>Product Research Tool</h1>
<form method="get">
  Name: <input name="q" value="{{ q }}">
  Min £: <input name="min" size="5" value="{{ mn }}">
  Max £: <input name="max" size="5" value="{{ mx }}">
  <button>Filter</button> <a href="/">Reset</a>
</form>
<div class="stats">
  Total: <b>{{ rows|length }}</b> shown |
  Average price (all products): <b>£{{ "%.2f"|format(avg or 0) }}</b><br>
  Cheapest: <b>{{ cheap.name if cheap else '-' }}</b> (£{{ cheap.price if cheap else '-' }}) |
  Most expensive: <b>{{ exp.name if exp else '-' }}</b> (£{{ exp.price if exp else '-' }})
</div>
<table>
<tr><th>ID</th><th>Name</th><th>Price (£)</th><th>Availability</th><th>URL</th></tr>
{% for r in rows %}
<tr><td>{{ r.id }}</td><td>{{ r.name }}</td><td>{{ "%.2f"|format(r.price) }}</td>
<td>{{ r.availability }}</td><td><a href="{{ r.url }}" target="_blank">link</a></td></tr>
{% endfor %}
</table>
"""


def to_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


@app.route("/")
def index():
    database.init_db()
    q = request.args.get("q", "")
    mn_raw, mx_raw = request.args.get("min", ""), request.args.get("max", "")
    rows = database.search_and_filter(q, to_float(mn_raw, 0), to_float(mx_raw, 1e9))
    cheap = database.cheapest()
    exp = database.most_expensive()
    return render_template_string(
        PAGE, rows=rows, q=q, mn=mn_raw, mx=mx_raw,
        avg=database.average_price(),
        cheap=cheap[0] if cheap else None, exp=exp[0] if exp else None,
    )


if __name__ == "__main__":
    app.run(debug=True)
