# ZTE Crawler - Quick Start Guide

## Installation

### Prerequisites
- Python 3.6 or higher
- pip package manager

### Setup

1. **Navigate to project directory:**
```bash
cd /path/to/zte-crawler
```

2. **Create and activate virtual environment (recommended):**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the Crawler

### Basic Usage

Start crawling www.zte.com.cn with default settings:
```bash
python main.py
```

This will:
- Crawl the homepage of www.zte.com.cn (Level 1)
- Follow all discovered links to get Level 2 pages
- Follow all discovered links from Level 2 to get Level 3 pages
- Extract text content from each page
- Store everything in `zte_crawler.db` SQLite database

### Monitor Progress

The crawler will display progress as it runs:
```
Starting crawler for https://www.zte.com.cn
Max levels: 3

=== Crawling Level 1 ===
URLs to process: 1
[1/1] Processing: https://www.zte.com.cn
  ✓ Stored: ZTE | ICT Solutions & Telecommunication

=== Crawling Level 2 ===
URLs to process: 45
[1/45] Processing: https://www.zte.com.cn/en/about
  ✓ Stored: About ZTE
...

=== Crawling Complete ===

Total pages crawled: 150
  Level 1: 1 pages
  Level 2: 45 pages
  Level 3: 104 pages
```

## Viewing Results

### Query Database

View all crawled pages:
```bash
python main.py --query
```

This displays:
- Total number of pages
- Pages organized by level
- URL, title, and timestamp for each page

### Direct Database Access

Access the database file directly with SQLite:
```bash
sqlite3 zte_crawler.db
sqlite> SELECT COUNT(*) FROM pages;
sqlite> SELECT url, title, level FROM pages WHERE level = 1;
sqlite> .quit
```

## Advanced Options

### Custom Base URL
```bash
python main.py --url https://www.zte.com.cn/en
```

### Custom Database File
```bash
python main.py --db my_crawl.db
```

### Adjust Timeout
For slower connections:
```bash
python main.py --timeout 20
```

### Increase Retries
```bash
python main.py --retries 5
```

### Combine Options
```bash
python main.py --url https://www.zte.com.cn/en --db en_crawl.db --timeout 15 --retries 5 --query
```

## Performance Tips

1. **First Run**: Initial crawl may take time (typically 5-30 minutes depending on site size)
2. **Database Size**: Typical crawl stores ~150-300 MB in database
3. **Network**: Ensure stable internet connection; crawler will retry on failures
4. **Rate Limiting**: Built-in 1-second delay between requests (respectful to server)

## Troubleshooting

### Crawler Hangs
- Press Ctrl+C to stop
- Data up to that point is already saved in database
- Can resume by running crawler again (duplicates are skipped)

### Database File Locked
- Make sure no other process is accessing `zte_crawler.db`
- Delete the database to start fresh: `rm zte_crawler.db`

### Memory Issues
- Content per page is limited to 50,000 characters
- If database becomes too large, rename old file and start new crawl

### Connection Errors
- Check internet connection
- Try increasing timeout: `--timeout 20 --retries 5`
- Some pages may be temporarily unavailable (crawler skips these gracefully)

## Testing

Run the included test suite:
```bash
python test_crawler.py
```

All 17 tests should pass, verifying:
- URL normalization and filtering
- Database operations
- HTML content extraction
- Integration functionality

## Project Structure

```
.
├── main.py                 # Entry point
├── crawler.py             # Main crawler logic
├── database.py            # Database management
├── test_crawler.py        # Unit tests
├── requirements.txt       # Python dependencies
├── README.md              # Full documentation
├── QUICKSTART.md          # This file
├── .gitignore            # Git ignore rules
└── zte_crawler.db        # SQLite database (created on first run)
```

## Next Steps

1. Read `README.md` for detailed documentation
2. Review source code comments for implementation details
3. Customize crawler settings for your specific needs
4. Export data as needed from SQLite database

## Support

For issues or questions:
1. Check the error messages in console output
2. Review the `README.md` for detailed documentation
3. Examine the source code comments for clarification
