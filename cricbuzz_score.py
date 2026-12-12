import argparse
import sys
import time

import pyautogui

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

URL = "https://www.cricbuzz.com/"

# SELECTOR - how it was chosen:
# Every match card on Cricbuzz is a link to a page like
#   /live-cricket-scores/<match-id>/<team-vs-team-slug>
# The CSS class names on Cricbuzz change often, but this URL pattern is the
# part of the site that stays put, so we select on the href, not on a class.
# Check it yourself: open cricbuzz.com, press F12, Console tab, run
#   document.querySelectorAll('a[href*="/live-cricket-scores/"]')
MATCH_SELECTOR = 'a[href*="/live-cricket-scores/"]'

# Cards with these words are not in progress (not started yet)
NOT_LIVE_HINTS = ("preview", "starts at", "match starts", "toss")

WAIT_MS = 20_000  # maximum time to wait for the element, in milliseconds
STEP_DELAY_SECONDS = 4


def pause_between_steps():
    """Pause for 4 seconds so each browser step is easy to watch."""
    time.sleep(STEP_DELAY_SECONDS)


def clean_lines(text):
    """Split card text into non-empty, trimmed lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def pick_card(cards):
    """Return the first card that looks live; otherwise the first card."""
    for card in cards:
        try:
            text = card.inner_text().lower()
        except Exception:
            continue
        if text.strip() and not any(h in text for h in NOT_LIVE_HINTS):
            return card
    return cards[0] if cards else None


def main():
    parser = argparse.ArgumentParser(description="Capture a live Cricbuzz score.")
    parser.add_argument("--headless", action="store_true",
                        help="run without opening a visible browser window")
    parser.add_argument("--debug", action="store_true",
                        help="print the text of every match card found")
    parser.add_argument("--url", default=URL, help="page to open (default: cricbuzz.com)")
    args = parser.parse_args()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=args.headless)
        # A normal desktop browser identity; some sites treat the default
        # headless user agent differently.
        context = browser.new_context(
            viewport={"width": 1366, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            ),
        )
        page = context.new_page()

        if not args.headless:
            pyautogui.hotkey("win", "up")
            pause_between_steps()

        try:
            pyautogui.hotkey("ctrl", "l")
            pause_between_steps()
            pyautogui.write(args.url, interval=0.08)
            pause_between_steps()
            pyautogui.press("enter")
            pause_between_steps()
            page.wait_for_load_state("domcontentloaded", timeout=30_000)
            pause_between_steps()
        except PlaywrightTimeout:
            print("Could not load the page in 30 seconds. Check your internet and try again.")
            browser.close()
            return 1
        except Exception as err:  # DNS failure, offline, blocked, etc.
            print(f"Could not open {args.url}: {err}")
            browser.close()
            return 1

        # The score arrives AFTER the page loads (JavaScript), so wait for the
        # element itself. This returns the moment it appears, and gives up
        # cleanly after WAIT_MS if it never does.
        try:
            page.wait_for_selector(MATCH_SELECTOR, state="visible", timeout=WAIT_MS)
            pause_between_steps()
        except PlaywrightTimeout:
            print("No live match found right now (no score appeared within "
                  f"{WAIT_MS // 1000} seconds).")
            page.screenshot(path="score.png")
            print("saved score.png (page as it looked, for reference)")
            browser.close()
            return 0

        cards = page.query_selector_all(MATCH_SELECTOR)
        pause_between_steps()

        if args.debug:
            print(f"Found {len(cards)} match link(s):")
            for i, c in enumerate(cards, 1):
                lines = clean_lines(c.inner_text())
                print(f"  {i}. {' | '.join(lines) if lines else '(no text)'}")
            print()
            pause_between_steps()

        card = pick_card(cards)
        lines = clean_lines(card.inner_text()) if card else []

        if not lines:
            print("A match link was found but it had no score text yet.")
        else:
            for line in lines:
                print(line)
            pause_between_steps()

        # Open the first available match card from the Cricbuzz main page.
        if card:
            card.scroll_into_view_if_needed()
            pause_between_steps()
            card.click()
            pause_between_steps()
            page.wait_for_load_state("domcontentloaded", timeout=30_000)
            pause_between_steps()

        # Screenshot the selected match page.
        page.screenshot(path="score.png")
        pause_between_steps()
        print("saved score.png")

        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())