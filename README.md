# Project 2: Dynamic Job Listings Aggregator

This project is an advanced web scraper designed to extract job listings from a dynamic, JavaScript-rendered website (Indeed.com). It navigates through multiple pages, extracts job details, and stores them in a persistent SQLite database, ensuring no duplicate entries are saved.

The scraper is fully configurable via command-line arguments or environment variables and is containerized with Docker for seamless, reproducible deployment. This project demonstrates handling modern web technologies and building robust, automated data pipelines.

## Skills Demonstrated

*   **Dynamic Content Scraping:** Using `Selenium` and `geckodriver` to control a headless Firefox browser, render JavaScript, and interact with web elements.
*   **Robust Automation:** Implementing explicit waits (`WebDriverWait`) and handling dynamic pop-ups to create a reliable scraper.
*   **Pagination:** Programmatically navigating through multiple pages of search results.
*   **Database Storage:** Using `SQLite` for structured, persistent data storage with unique constraints to prevent duplicates.
*   **Containerization:**
    *   Creating a multi-stage `Dockerfile` that installs a browser (Firefox), a WebDriver, and all Python dependencies.
    *   Using `Docker Compose` to manage the application, environment variables, and data persistence with volumes.
*   **Configuration Management:**
    *   Using Python's `argparse` for flexible local execution via command-line arguments.
    *   Using environment variables and `.env` files for professional configuration within Docker.
*   **Object-Oriented Programming:** Structuring the code into a clean, maintainable `IndeedScraper` class.

## Prerequisites

*   Python 3.9+
*   Docker and Docker Compose

## Setup & Usage

First, clone the repository to your local machine.

### Method 1: Running with Docker (Recommended)

This is the simplest and most reliable way to run the scraper.

1.  **Configure the Search (Optional):**
    Create a file named `.env` in the project's root directory to specify your search query and location.
    ```
    # .env
    JOB_QUERY=Data Scientist
    JOB_LOCATION=Chicago, IL
    ```
    If you don't create a `.env` file, the scraper will use the default values ("Python Developer" in "New York, NY").

2.  **Build and Run the Container:**
    From the project's root directory, execute the following command. This will build the Docker image and start the scraper.
    ```bash
    docker compose up --build
    ```

### Method 2: Running Locally (for Development)

This method is suitable for development and making changes to the script.

1.  **Download WebDriver:**
    Ensure you have the `geckodriver` executable inside the `drivers/` directory.

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the scraper script with arguments:**
    You can specify the job title and location using command-line flags.
    ```bash
    # Search for "React Developer" in "Remote"
    python scraper.py --query "React Developer" --location "Remote"

    # Use short-form arguments
    python scraper.py -q "Data Engineer" -l "San Francisco, CA"

    # Run with default values
    python scraper.py
    ```

## Output

After the script successfully runs, a `data` directory will be created in the project root containing:

*   `jobs.db`: A SQLite database file with all the unique job listings found. You can inspect this file with any SQLite browser.
*   `debug.html` (if created): This file will contain the raw HTML of a page if the scraper fails to find any job listings on it, which is useful for debugging selectors.

## Project Structure

```
Dynamic Content Scraper/
├── scraper.py            # The main Python scraper script (class-based)
├── requirements.txt      # Python package dependencies
├── Dockerfile            # Instructions for building the Docker image with Selenium/Firefox
├── docker-compose.yml    # Defines the Docker service, environment, and volumes
├── .env                  # (Optional) Environment variables for Docker configuration
├── README.md             # This file
├── drivers/
│   └── geckodriver       # WebDriver for local execution
└── data/                 # (Generated) Contains the output database
    └── jobs.db
```

---

This completes Project 2. You now have a powerful, professional, and well-documented scraping application in your portfolio.

<!--
[PROMPT_SUGGESTION]Let's add a feature to limit the number of pages scraped.[/PROMPT_SUGGESTION]
[PROMPT_SUGGESTION]Let's start Project 3. What's the plan for scraping data behind a login?[/PROMPT_SUGGESTION]
-->