# Project Setup & Execution Guide

## Prerequisites
- Python >= 3.10
- uv (Python package manager)

## Initial Setup
Run the following command from the project root directory:
```bash
uv sync
```

## Execution Steps

### Task 1 - Web Scraping & Crawling
From root directory, navigate to `src` directory and execute:
```bash
uv run python scrape.py
```

### Task 2 - External API Integration
From root directory, navigate to `src` directory and execute:
```bash
uv run python scrape_2.py
```

### Task 3 - Build Your Own REST API
From root directory, navigate to `src` directory and execute:
```bash
uv run python server.py
```

## Output Files
Located in the `src` directory:
- `books.json` - Output from Task 1
- `books_with_country.json` - Output from Task 2