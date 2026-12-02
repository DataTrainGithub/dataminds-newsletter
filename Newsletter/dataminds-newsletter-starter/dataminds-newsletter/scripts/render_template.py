#!/usr/bin/env python3
"""
Render the WPBakery newsletter template with sorted articles.
"""
import json
import sys
import argparse
from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

# Get paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "examples"
OUTPUT_DIR = PROJECT_ROOT / "output"
SUMMARIES_FILE = OUTPUT_DIR / "summaries.json"
OUTPUT_FILE = OUTPUT_DIR / "post-with-placeholders.txt"

parser = argparse.ArgumentParser()
parser.add_argument("--month", default=date.today().strftime("%B"))
parser.add_argument("--year", type=int, default=date.today().year)
parser.add_argument("--summaries", type=Path, default=SUMMARIES_FILE)
args = parser.parse_args()

# Load articles
with open(args.summaries, "r", encoding="utf-8") as f:
    articles = json.load(f)

# Sort by category (alphabetically), then maintain original order within categories
articles_sorted = sorted(articles, key=lambda x: x["category"])

# Set up Jinja2
env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=False,  # We're generating plain text/shortcode, not HTML
    trim_blocks=True,
    lstrip_blocks=True
)

# Add urlencode filter
env.filters['urlencode'] = lambda s: s.replace(':', '%3A').replace('/', '%2F').replace('?', '%3F').replace('&', '%26')

# Load template
template = env.get_template("template.txt")

# Render
# Note: The template expects summaries to be body text only (no "Author: X\n\nIn..." preamble)
# Our summaries include the full formatted version, so we need to pass them as-is
# The template will add "Author: <name>" separately

rendered = template.render(
    month_name=args.month,
    year=args.year,
    articles=articles_sorted
)

# Write output
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(rendered)

print(f"✓ Rendered {len(articles_sorted)} articles sorted by {len(set(a['category'] for a in articles_sorted))} categories")
print(f"✓ Output: {OUTPUT_FILE}")
print(f"\nCategory breakdown:")
for cat in sorted(set(a['category'] for a in articles_sorted)):
    count = sum(1 for a in articles_sorted if a['category'] == cat)
    print(f"  {cat}: {count} article(s)")
