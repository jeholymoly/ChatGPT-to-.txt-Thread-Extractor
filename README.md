# ChatGPT Thread Extractor

This tool scrapes ChatGPT conversation threads from shared public links and saves them as organized `.txt` files. It uses Playwright for scraping and Python for processing the data.

## Features

-   Scrapes entire ChatGPT threads from the public share links.
-   Saves conversations first as structured JSON, then converts them to formatted `.txt` files.
-   Logs failed URLs and errors for easier debugging.

## Core Use Case: From ChatGPT to NotebookLM

This tool was created to streamline a learning workflow, specifically for using ChatGPT to generate study materials and then importing them into a tool like Google's NotebookLM for analysis and practice.

The traditional method requires manually opening each conversation, selecting all the text, and copying it over. This tool automates that entire process. By providing a simple script to extract conversations from shared links, it bridges the gap between generating content in ChatGPT and using it in other powerful platforms for study and practice.

## How It Works

The process is managed by a main Python script (`bulk_process.py`):
1.  It reads a list of ChatGPT share URLs from `input/urls.txt`.
2.  For each URL, it invokes a Node.js scraper (`scraper/scrapeThread.js`) using Playwright to extract the conversation and save it as a JSON file.
3.  It then processes the JSON file, formatting the conversation into a clean `.txt` file, and saves it in the `output/txt` directory.

## Installation

1.  **Clone the repository:**
    ```
    git clone https://github.com/jeholymoly/ChatGPT-to-.txt-Thread-Extractor.git
    cd ChatGPT-to-.txt-Thread-Extractor
    ```

2.  **Install Python dependencies:**
    ```
    pip install -r requirements.txt
    ```

3.  **Install Node.js dependencies:**
    ```
    npm install
    ```

4.  **Install Playwright browsers:** The scraper needs browser binaries to run.
    ```
    npx playwright install
    ```

## Usage

1.  **Get your ChatGPT Links:** In ChatGPT, open the conversation you want to save. Click the **Share** button (often an icon with an upward arrow) and copy the generated public link.

2.  **Add Links to Input File:** Paste each link into the `input/urls.txt` file. Make sure to put only one URL per line.

3.  **Run the Script:** Open your terminal and run the main processing script:
    ```
    python bulk_process.py
    ```

4.  **Find Your Output:** The final `.txt` files will be saved in the `output/txt` directory.