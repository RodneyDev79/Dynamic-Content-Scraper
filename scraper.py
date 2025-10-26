import time
import json
import os
import argparse
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
import sqlite3
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from urllib.parse import urlencode
from selenium.common.exceptions import NoSuchElementException, TimeoutException

# --- Configuration ---
# Check if running in Docker to set the correct driver path
if os.getenv("RUNNING_IN_DOCKER"):
    GECKODRIVER_PATH = "/usr/local/bin/geckodriver"
else:
    GECKODRIVER_PATH = "./drivers/geckodriver"

DB_FILE = "data/jobs.db"

class IndeedScraper:
    def __init__(self, target_url: str, driver_path: str, db_file: str):
        self.target_url = target_url
        self.driver_path = driver_path
        self.db_file = db_file
        self.driver = None

    def _setup_driver(self):
        """Sets up and returns a Firefox WebDriver instance."""
        print("Setting up Selenium WebDriver...")
        firefox_options = Options()
        firefox_options.add_argument("-headless")
        firefox_options.add_argument("--width=1920")
        firefox_options.add_argument("--height=1080")
        service = Service(executable_path=self.driver_path)
        self.driver = webdriver.Firefox(service=service, options=firefox_options)

    def _parse_job_listings(self, html_content: str) -> list[dict]:
        """Parses the HTML to find job listing details."""
        soup = BeautifulSoup(html_content, 'html.parser')
        jobs = []
        job_cards = soup.select('div.cardOutline')

        for card in job_cards:
            title_element = card.select_one('h2.jobTitle a span')
            title = title_element.text.strip() if title_element else "N/A"

            company_element = card.select_one('span[data-testid="company-name"]')
            company = company_element.text.strip() if company_element else "N/A"

            location_element = card.select_one('div[data-testid="text-location"]')
            location = location_element.text.strip() if location_element else "N/A"

            link_element = card.select_one('h2.jobTitle a')
            link = "https://www.indeed.com" + link_element['href'] if link_element else "N/A"

            if title != "N/A" and company != "N/A":
                jobs.append({"title": title, "company": company, "location": location, "link": link})
        return jobs

    def _init_db(self):
        """Initializes the SQLite database."""
        os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT,
                link TEXT NOT NULL UNIQUE,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
        print(f"Database '{self.db_file}' initialized.")

    def _save_jobs_to_db(self, jobs: list[dict]):
        """Saves a list of jobs to the database."""
        if not jobs:
            return
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        insert_query = "INSERT OR IGNORE INTO jobs (title, company, location, link) VALUES (?, ?, ?, ?)"
        jobs_to_insert = [(job['title'], job['company'], job['location'], job['link']) for job in jobs]
        cursor.executemany(insert_query, jobs_to_insert)
        conn.commit()
        print(f"Attempted to save {len(jobs)} jobs. Saved {cursor.rowcount} new jobs to the database.")
        conn.close()

    def run(self):
        """Main execution method to run the scraper."""
        self._setup_driver()
        self._init_db()

        try:
            print(f"Navigating to {self.target_url}...")
            self.driver.get(self.target_url)
            wait = WebDriverWait(self.driver, 10)

            try:
                print("Checking for pop-ups...")
                close_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[aria-label="close"]')))
                close_button.click()
                print("Pop-up closed.")
            except TimeoutException:
                print("No pop-up found or it was not clickable. Continuing...")

            page_count = 1
            while True:
                print(f"\n--- Scraping Page {page_count} ---")
                try:
                    print("Waiting for job listings to load...")
                    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.cardOutline")))
                    print("Page loaded. Parsing job listings...")
                except TimeoutException:
                    print("Timed out waiting for job cards. Assuming no more results.")
                    break

                page_source = self.driver.page_source
                job_listings = self._parse_job_listings(page_source)

                if job_listings:
                    print(f"Successfully extracted {len(job_listings)} job listings from the page.")
                    self._save_jobs_to_db(job_listings)
                else:
                    print("No job listings found on this page. Saving page source to debug.html for inspection.")
                    with open("data/debug.html", "w", encoding="utf-8") as f:
                        f.write(self.driver.page_source)
                    break

                try:
                    next_button = self.driver.find_element(By.CSS_SELECTOR, 'a[data-testid="pagination-page-next"]')
                    print("Found 'Next' button. Navigating to the next page...")
                    next_button.click()
                    page_count += 1
                    time.sleep(2)
                except NoSuchElementException:
                    print("No 'Next' page button found. Scraping complete.")
                    break
        except Exception as e:
            print(f"An error occurred: {e}")
        finally:
            if self.driver:
                print("Closing WebDriver...")
                self.driver.quit()

if __name__ == "__main__":
    # Check for environment variables (for Docker) first
    job_query = os.getenv("JOB_QUERY", "Python Developer")
    job_location = os.getenv("JOB_LOCATION", "New York, NY")

    # If not running in Docker, parse command-line arguments
    if not os.getenv("RUNNING_IN_DOCKER"):
        parser = argparse.ArgumentParser(description="Scrape job listings from Indeed.")
        parser.add_argument("-q", "--query", type=str, default=job_query, help="The job title to search for.")
        parser.add_argument("-l", "--location", type=str, default=job_location, help="The location to search in.")
        args = parser.parse_args()
        job_query = args.query
        job_location = args.location

    # Build the URL
    query_params = {'q': job_query, 'l': job_location}
    encoded_params = urlencode(query_params)
    target_url = f"https://www.indeed.com/jobs?{encoded_params}"

    print(f"Starting scraper for job: '{job_query}' in '{job_location}'")

    scraper = IndeedScraper(
        target_url=target_url,
        driver_path=GECKODRIVER_PATH,
        db_file=DB_FILE
    )
    scraper.run()