"""Check that the page renders refreshed release data instead of its demo."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    feed = ROOT / "data/updates.json"
    payload = json.loads(feed.read_text(encoding="utf-8"))
    titles = {item["title"] for item in payload["items"]}
    if not titles:
        raise SystemExit("The release feed has no items.")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.route("https://smoke.example/", lambda route: route.fulfill(path=ROOT / "index.html"))
        page.route(
            "https://smoke.example/data/updates.json", lambda route: route.fulfill(path=feed)
        )
        page.goto("https://smoke.example/")
        cards = page.locator(".update-card .card-title")
        cards.first.wait_for(state="attached")
        if not set(cards.all_text_contents()) <= titles:
            raise SystemExit("The release page rendered values outside the refreshed feed.")
        print(f"Rendered {cards.count()} release cards.")


if __name__ == "__main__":
    main()
