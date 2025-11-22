# ZTE Web Crawler

A Python web crawler tool for extracting content from www.zte.com.cn website (1-3 levels of links) and storing the data in a SQLite database.

## Features

- **Automatic Link Discovery**: Automatically discovers and follows links up to 3 levels deep
- **Content Extraction**: Extracts text content from HTML pages, removing scripts, styles, and metadata
- **Database Storage**: Stores crawled data including URL, page title, text content, and timestamp
- **Error Handling**: Robust exception handling with retry logic for failed requests
- **Self-Contained**: Uses SQLite database with no external dependencies beyond Python
- **Easy Installation**: Simple setup with pip-installable dependencies
- **Rate Limiting**: Built-in delays between requests to be respectful to the server
- **Query Functionality**: Ability to query stored data from the database

## Requirements

- Python 3.6+
- See `requirements.txt` for Python package dependencies

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd <repository-name>
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Crawler

Start crawling www.zte.com.cn with default settings:
```bash
python main.py
```

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --url URL              Base URL to start crawling from (default: https://www.zte.com.cn)
  --db DB_PATH          Path to SQLite database file (default: zte_crawler.db)
  --timeout SECONDS     Request timeout in seconds (default: 10)
  --retries COUNT       Maximum number of retries for failed requests (default: 3)
  --query               Query database instead of crawling
  -h, --help            Show help message
```

### Examples

Crawl from custom URL:
```bash
python main.py --url https://www.zte.com.cn/en
```

Use custom database:
```bash
python main.py --db my_crawl.db
```

Query the database:
```bash
python main.py --query --db zte_crawler.db
```

Increase timeout for slower connections:
```bash
python main.py --timeout 15 --retries 5
```

## Database Schema

The SQLite database includes a `pages` table with the following columns:

- **id** (INTEGER): Primary key
- **url** (TEXT): The page URL (unique)
- **title** (TEXT): The page title extracted from `<title>` tag
- **content** (TEXT): Extracted text content (limited to 50,000 characters)
- **level** (INTEGER): Link level (1-3)
- **timestamp** (DATETIME): Timestamp when the page was crawled
- **created_at** (DATETIME): When the record was created

## How It Works

1. **Initialization**: Starts from the base URL (www.zte.com.cn by default)
2. **Level 1 Crawling**: Fetches the homepage and extracts all internal links
3. **Level 2 Crawling**: For each link found in Level 1, fetches the page and extracts links
4. **Level 3 Crawling**: For each link found in Level 2, fetches the page and extracts links
5. **Content Extraction**: For each page, extracts text content and title
6. **Database Storage**: Stores all extracted data with metadata
7. **Summary**: Displays statistics about the crawl

## Features Details

### URL Normalization
- Removes URL fragments
- Filters out non-HTTP links (mailto, javascript, tel, ftp)
- Validates that URLs are from the same domain
- Normalizes trailing slashes

### Content Extraction
- Removes script and style tags
- Removes HTML metadata
- Cleans up whitespace
- Limits content to 50,000 characters for storage efficiency

### Error Handling
- Retry logic with exponential backoff
- Timeout handling
- Connection error handling
- HTTP error handling (including 404 detection)
- Graceful degradation - continues even if individual pages fail

### Rate Limiting
- 1 second delay between requests
- Exponential backoff for retries (2^attempt seconds)
- Connection pooling for efficiency

## Database Queries

You can also query the database programmatically:

```python
from database import Database

db = Database('zte_crawler.db')

# Get all pages
pages = db.get_all_pages()

# Get pages at specific level
level_1_pages = db.get_pages_by_level(1)

# Get statistics
count = db.get_page_count()
counts_by_level = db.get_level_counts()

db.close()
```

## Performance Considerations

- The crawler uses connection pooling via `requests.Session` for efficiency
- Database uses indexes on URL and level columns for fast queries
- Content is limited to 50,000 characters to manage storage
- Default timeout is 10 seconds - adjust for network conditions

## Troubleshooting

### Crawler is slow
- Increase the timeout if you have a slow connection: `--timeout 20`
- The rate limiting (1 second between requests) is intentional

### Database file is large
- The content field is limited to 50,000 characters per page
- Clean up old database files before starting a new crawl

### Some pages are not crawled
- Check console output for error messages
- Some pages may have anti-scraping protections
- The crawler respects robots.txt conventions implicitly via delays

## License

This project is provided as-is for educational and authorized web scraping purposes.

## Compliance

When using this crawler:
- Respect the website's robots.txt and terms of service
- Use appropriate rate limiting (already implemented)
- Identify your crawler with proper User-Agent headers (already configured)
- Don't overload the server with excessive requests
