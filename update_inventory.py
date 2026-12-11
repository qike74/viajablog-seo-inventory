import csv
import json
import time
import urllib.request
import urllib.error
from html import unescape

API_URL = "https://www.viajablog.com/wp-json/wp/v2/posts"
OUTPUT_FILE = "viajablog_seo_inventory.csv"

all_posts = []
page = 1

while True:
    url = (
        f"{API_URL}?per_page=100&page={page}"
        "&status=publish"
        "&_fields=id,date,modified,link,title,categories"
    )

    print(f"Retrieving page {page}...")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ViajablogSEOInventory/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            posts = json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        if error.code == 400 and page > 1:
            break
        raise

    if not posts:
        break

    all_posts.extend(posts)
    page += 1

    time.sleep(0.2)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Title",
        "URL",
        "Published",
        "Last Modified",
        "Categories"
    ])

    for post in all_posts:
        writer.writerow([
            unescape(post["title"]["rendered"]),
            post["link"],
            post["date"],
            post["modified"],
            ",".join(map(str, post.get("categories", [])))
        ])

print(f"Successfully exported {len(all_posts)} articles.")
print(f"CSV saved as {OUTPUT_FILE}")
