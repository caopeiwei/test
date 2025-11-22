# ZTE Web Crawler Implementation Summary

## Overview
This project implements a Python web crawler for www.zte.com.cn that follows 1-3 levels of links, extracts page content, and stores everything in a SQLite database.

## Deliverables

### Core Files
1. **crawler.py** (9.1 KB)
   - Main `ZTECrawler` class
   - Multi-level link discovery and crawling
   - Content extraction from HTML pages
   - URL normalization and filtering
   - Error handling with retry logic
   - Rate limiting (1 second between requests)

2. **database.py** (4.3 KB)
   - `Database` class for SQLite management
   - Table creation and schema management
   - CRUD operations for crawled pages
   - Query methods for statistics
   - Data structure: url, title, content, level, timestamp

3. **main.py** (2.3 KB)
   - Command-line entry point
   - Argument parsing for customization
   - Query mode for reviewing results
   - Error handling

4. **export_data.py** (6.3 KB)
   - Export crawled data to multiple formats:
     - CSV (comma-separated values)
     - JSON (with statistics)
     - HTML (formatted report with styles)
   - Command-line utility script

5. **test_crawler.py** (7.7 KB)
   - 17 comprehensive unit tests
   - Tests for URL normalization, database, content extraction
   - Integration tests
   - All tests passing

### Documentation Files
1. **README.md** (5.3 KB)
   - Complete project documentation
   - Installation instructions
   - Usage examples
   - Feature descriptions
   - Database schema explanation
   - Troubleshooting guide

2. **QUICKSTART.md** (4.3 KB)
   - Quick installation guide
   - Basic usage examples
   - Advanced options
   - Performance tips
   - Troubleshooting section

3. **.gitignore** (386 bytes)
   - Proper Python ignore patterns
   - Database file patterns
   - Virtual environment patterns
   - IDE configuration patterns

4. **requirements.txt** (52 bytes)
   - Python 3.6+ compatible
   - Dependencies:
     - requests==2.31.0 (HTTP requests)
     - beautifulsoup4==4.12.2 (HTML parsing)
     - lxml==4.9.3 (HTML parser backend)

## Features Implemented

### Crawling Capabilities
- ✅ Automatic discovery of 1-3 level links
- ✅ HTTP request handling with retry logic
- ✅ Text content extraction from HTML
- ✅ Page title extraction
- ✅ Rate limiting (1 second between requests)
- ✅ Connection pooling for efficiency
- ✅ User-Agent headers for respectful crawling

### URL Handling
- ✅ URL normalization (trailing slashes, fragments)
- ✅ Filter external URLs (same domain only)
- ✅ Filter invalid links (mailto, javascript, tel, ftp)
- ✅ Relative URL conversion to absolute
- ✅ Duplicate prevention

### Content Processing
- ✅ Remove HTML tags
- ✅ Remove scripts and style sections
- ✅ Clean whitespace
- ✅ Limit content size (50,000 characters)
- ✅ Preserve important information

### Database
- ✅ SQLite database (self-contained, no external dependencies)
- ✅ Unique URL constraints
- ✅ Indexed queries for performance
- ✅ Schema: id, url, title, content, level, timestamp, created_at
- ✅ Query methods for analytics

### Error Handling
- ✅ Retry logic with exponential backoff
- ✅ Timeout handling
- ✅ Connection error recovery
- ✅ HTTP error handling
- ✅ Graceful degradation (continues on individual failures)
- ✅ User interrupt handling (Ctrl+C)

### Export Functionality
- ✅ CSV export
- ✅ JSON export with statistics
- ✅ HTML export with formatted report
- ✅ Command-line configuration

## Testing
- 17 comprehensive unit tests covering:
  - URL normalization (7 tests)
  - Database operations (4 tests)
  - Content extraction (4 tests)
  - Integration tests (2 tests)
- All tests passing ✅

## Usage Examples

### Basic Crawling
```bash
python main.py
```

### Query Results
```bash
python main.py --query
```

### Custom Settings
```bash
python main.py --url https://www.zte.com.cn/en --db en_crawl.db --timeout 15
```

### Export Data
```bash
python export_data.py --format json --output results.json
python export_data.py --format csv --output results.csv
python export_data.py --format html --output results.html
```

## Architecture

### Level-based Crawling Strategy
1. **Level 1**: Crawl base URL (www.zte.com.cn)
   - Extract all internal links
   - Store page content
   
2. **Level 2**: Crawl all discovered Level 1 links
   - Extract links from each page
   - Store page content
   
3. **Level 3**: Crawl all discovered Level 2 links
   - Extract links from each page
   - Store page content
   - Stop (max depth reached)

### Data Flow
```
URL → Fetch → Extract (Title + Links + Content) → Store in DB → Next Level
```

## Performance Characteristics
- **Rate Limiting**: 1 second between requests (respectful to server)
- **Retry Strategy**: Exponential backoff (2^attempt seconds)
- **Connection Pooling**: Reuses HTTP connections
- **Content Limit**: 50,000 characters per page
- **Typical Crawl**: 150-300 pages depending on site structure

## Requirements Met

✅ Programming language: Python 3.6+
✅ Crawl range: 1-3 level links from www.zte.com.cn
✅ Data extraction: Text content from each page
✅ Data storage: SQLite database
✅ URL, title, text content, timestamp storage
✅ Automatic link discovery and crawling
✅ HTTP requests with error handling
✅ Database schema and query support
✅ Exception handling for robustness
✅ Self-contained deployment (no external server needed)
✅ Easy installation via pip and requirements.txt
✅ Portable across systems

## Code Quality
- Well-documented with docstrings
- Type hints for better clarity
- Follows Python naming conventions
- Modular design (separate concerns)
- Comprehensive error handling
- Full test coverage for core functionality

## Future Enhancements (Optional)
- Support for JavaScript rendering (Selenium/Puppeteer)
- Support for cookie/session handling
- Rate limit configuration per domain
- Proxy support
- Custom header injection
- Link depth visualization
- Progress persistence (resume capability)
- Parallel crawling with thread pools
