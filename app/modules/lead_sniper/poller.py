"""
poller.py — Main logic for lead-hunter/dorking job.

This module will eventually:
- Read your config files (dork search packs, etc)
- Build Google search queries (dorks)
- Attach to the correct Chrome profile/port for browser automation
- Classify search results
- Compose and send outreach messages

For now, it just demonstrates receiving a list of profiles/ports from the orchestrator and "preparing" for action.
"""

import os
import json
import asyncio
import requests
from pyppeteer import connect


# Set absolute paths
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PACKS_JSON = os.path.join(
    PROJECT_ROOT, "app", "configs", "lead-sniper", "packs", "industry_packs.json"
)


def load_dork_packs():
    # Function to load full dork config from your JSON file.
    with open(PACKS_JSON, "r", encoding="utf-8") as file:
        data = json.load(file)
    return data


def build_dorks(
    dork_packs, category="digital_business_services", industry="web_design", locale="uk"
):
    """
    Given the loaded dork config, pick one industry and locale.
    Builds a list of Google dork search queries.
    """

    # You could generalize this to work for any industry/locale/intent
    platforms = dork_packs["platforms"]
    intent_includes = dork_packs["intent_includes"]
    intent_excludes = dork_packs["intent_excludes"]

    # Get the relevant keywords for the selected industry
    industry_terms = dork_packs["packs"][category][industry]

    # Build a list of search queries, one for each combo of intent + keyword + platform + locale
    dorks = []

    for platform in platforms:
        for intent in intent_includes:
            for term in industry_terms:
                query = f'site:{platform} "{intent}" "{term}" "{locale}"'
                dorks.append(query)

    return dorks


async def dork_worker(name: str, port: int, queue: asyncio.Queue):
    """
    A worker that connects to a browser instance and processes dorks from a queue.
    """
    browser = None
    try:
        print(f"[{name}] Worker starting, connecting to port {port}...")
        ws_url = f"http://localhost:{port}/json/version"
        resp = requests.get(ws_url).json()
        ws_endpoint = resp["webSocketDebuggerUrl"]
        browser = await connect(browserWSEndpoint=ws_endpoint, defaultViewport=None)
        print(f"[{name}] Worker connected.")

        while not queue.empty():
            dork_query = await queue.get()
            print(f"[{name}] Processing dork: {dork_query}")

            page = await browser.newPage()
            try:
                await page.goto("https://www.google.com", {"waitUntil": "networkidle2"})

                # Accept cookies if needed
                try:
                    await page.click(
                        'div[role="button"]:has-text("Accept all")', timeout=2000
                    )
                    await asyncio.sleep(1)
                except Exception:
                    pass  # Cookie button not found, continue

                await page.type('textarea[name="q"]', dork_query)
                await page.keyboard.press("Enter")

                try:
                    # Wait for either search results or a CAPTCHA
                    await page.waitForSelector("h3", {"timeout": 5000})
                except Exception:
                    # If results don't appear, check for a CAPTCHA
                    if await page.querySelector('iframe[src*="recaptcha"]'):
                        print(
                            f"[{name}] CAPTCHA detected. Please solve it in the browser window."
                        )
                        input("Press Enter to continue after solving...")
                        # After solving, wait for the results to appear
                        await page.waitForSelector(
                            "h3", {"timeout": 60000}
                        )  # Longer timeout

                # --- Set the results timeframe to the last 24 hours ---
                # 1. Click the "Tools" button to show the time filter
                await page.click('div[role="button"]:has-text("Tools")')
                await asyncio.sleep(0.5)  # Wait for dropdown animation

                # 2. Click the "Any time" dropdown to open the time options
                await page.click('div[aria-label="Any time"]')
                await asyncio.sleep(0.5)

                # 3. Click the "Past 24 hours" link and wait for navigation
                await asyncio.gather(
                    page.waitForNavigation({"waitUntil": "networkidle2"}),
                    page.click('a:has-text("Past 24 hours")'),
                )

                # Get the first 3 result titles
                titles = await page.evaluate(
                    """() => {
                        const resultNodes = document.querySelectorAll('div.g h3');
                        return Array.from(resultNodes).slice(0, 3).map(el => el.innerText);
                    }"""
                )

                print(f"[{name}] Results for dork: {dork_query}")
                for title in titles:
                    print(f"  - {title}")

            except Exception as e:
                print(f"[{name}] Error processing dork '{dork_query}': {e}")
            finally:
                await asyncio.sleep(5)
                await page.close()
                queue.task_done()
                await asyncio.sleep(2)  # Small delay between searches

    except Exception as e:
        print(f"[{name}] Worker failed: {e}")
    finally:
        if browser:
            await browser.disconnect()
        print(f"[{name}] Worker finished.")


async def search_google_dorks(ports, profiles, dorks):
    """
    Creates a queue of dorks and starts a worker for each browser profile to process them.
    """
    queue = asyncio.Queue()
    for dork in dorks:
        await queue.put(dork)

    tasks = [
        asyncio.create_task(dork_worker(profile, port, queue))
        for port, profile in zip(ports, profiles)
    ]
    await queue.join()  # Wait for all dorks to be processed


# Actual logic for the
def run_once(ports, profiles):
    """
    This is called by the orchestrator.
    Args:
      ports (list[int]): List of remote debugging ports (e.g., [9222, 9223])
      profiles (list[str]): Profile names that match ports 1:1 (e.g., ["sniper1", "sniper2"])
    """

    print("LeadSniper poller running for the following browser profiles: \n")

    for port, profile in zip(ports, profiles):
        print(f"> Profile '{profile}' up and running on port '{port}'")

    dork_packs = load_dork_packs()
    print("Building Google Dorks")

    dorks = build_dorks(
        dork_packs,
        category="digital_business_services",
        industry="web_design",
        locale="uk",
    )

    print(f"\nFirst 5 dork queries: \n")

    for dork in dorks[:5]:
        print(f" {dork}")

    print(f"\nTotal queries built: {len(dorks)}")

    # Call the async search function for all profiles/ports with just the first dork
    asyncio.run(search_google_dorks(ports, profiles, dorks))

    # TODO:
    # ----
    # Here’s where the main workflow will go:
    # 1. Load your industry/intent config files - Done
    # 2. Build dork search queries (Google search terms) - Done (Base Logic - We need to enhance operability for this function which we can do by unpacking in the api)
    # 3. Attach to each Chrome via portx
    # 4. Automate Google search, scrape results
    # 5. Filter: exclude ads, select "requests"
    # 6. Compose outreach messages
    # 7. Send via Chrome profile/account
    # 8. Track conversations (future)
    # ----

    print("\nPoller run complete. Ready to automate dorking + outreach per profile!")
