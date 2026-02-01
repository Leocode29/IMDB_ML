import os
import time
import random
import pandas as pd

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


# ============================================================
# PATH CONFIG
# ============================================================

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "imdb_movies_2024_raw.csv")

IMDB_URL = (
    "https://www.imdb.com/search/title/"
    "?title_type=feature&release_date=2024-01-01,2024-12-31"
)


# ============================================================
# DRIVER
# ============================================================

def launch_driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    return webdriver.Chrome(service=Service(), options=options)


# ============================================================
# RESUME SUPPORT
# ============================================================

def load_existing_urls():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        return set(df["movie_url"].tolist())
    return set()


def save_to_csv(df):
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    if os.path.exists(DATA_PATH):
        df.to_csv(DATA_PATH, mode="a", header=False, index=False)
    else:
        df.to_csv(DATA_PATH, index=False)
    print(f"✅ Saved {len(df)} movies")


# ============================================================
# SCRAPER
# ============================================================

def scrape_movies():
    MAX_CLICKS = 4          # 👈 change this value as needed
    click_count = 0
    driver = launch_driver()
    driver.get(IMDB_URL)
    time.sleep(5)

    existing_urls = load_existing_urls()
    print(f"🔁 Existing movies: {len(existing_urls)}")

    scraped_urls = set(existing_urls)
    all_cards_seen = 0

    while True:
        movie_cards = driver.find_elements(
            By.CSS_SELECTOR, ".ipc-metadata-list-summary-item"
        )

        new_cards = movie_cards[all_cards_seen:]
        print(f"🎬 New cards found: {len(new_cards)}")

        batch = []

        for card in new_cards:
            try:
                title = card.find_element(By.CSS_SELECTOR, "h3").text
                link = card.find_element(By.TAG_NAME, "a").get_attribute("href")

                if link in scraped_urls:
                    print("⏭ Skipping existing movie")
                    continue

                driver.execute_script("window.open(arguments[0]);", link)
                driver.switch_to.window(driver.window_handles[1])
                time.sleep(random.uniform(3, 6))

                try:
                    storyline = driver.find_element(
                        By.CSS_SELECTOR, "[data-testid='plot']"
                    ).text
                except:
                    storyline = "Storyline not available"

                batch.append({
                    "movie_name": title,
                    "storyline": storyline,
                    "movie_url": link
                })

                scraped_urls.add(link)

                driver.close()
                driver.switch_to.window(driver.window_handles[0])

                time.sleep(random.uniform(2, 4))

            except:
                continue

        if batch:
            save_to_csv(pd.DataFrame(batch))

        all_cards_seen = len(movie_cards)

        # Try clicking "50 more"
         
        try:
            if click_count >= MAX_CLICKS:
               print("🛑 Limit reached")
               break
        
            wait = WebDriverWait(driver, 10)
            load_more = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[.//text()='50 more']")
                )
            )
            driver.execute_script("arguments[0].click();",load_more)
            click_count += 1

            print(f"⬇️ Clicked '50 more' ({click_count}/{MAX_CLICKS})")         
            time.sleep(random.uniform(4, 6))
        
        except TimeoutException:
            print("🚫 No more movies to load")
            break

    driver.quit()
    print("✅ Scraping completed")

# ============================================================
# TOTAL LINES SCRAPPED
# ============================================================

    def get_total_lines(csv_path):
      if os.path.exists(csv_path):
        return sum(1 for _ in open(csv_path, encoding="utf-8")) - 1
    return 0

    total = get_total_lines(DATA_PATH)
    print(f"📊 Total movies scraped so far: {total}")
# ============================================================
# ENTRY
# ============================================================

if __name__ == "__main__":
    scrape_movies()