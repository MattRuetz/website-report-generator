# Website Report Generator

A Python tool for scanning websites and generating comprehensive quality reports. Identifies common SEO and accessibility issues including broken links, missing meta descriptions, images without ALT text, and more.

## Features

The tool scans your website and checks for:

- **Broken Links** - Identifies links that return errors or can't be reached
- **4XX Status Codes** - Finds pages returning client error status codes
- **Missing ALT Text** - Detects images without accessibility ALT attributes
- **Missing Meta Descriptions** - Identifies pages lacking meta description tags
- **Duplicate Meta Descriptions** - Finds pages sharing the same meta description
- **Too Long Titles** - Flags page titles exceeding SEO best practices (default: 60 characters)

## Installation

1. Clone or download this repository
2. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

Scan a website with default settings (uses both sitemap and crawling):

```bash
python src/cli.py https://example.com
```

### Command-Line Options

```
Usage: cli.py [OPTIONS] URL

Options:
  --mode [sitemap|crawl|both]  URL discovery mode (default: both)
  -o, --output PATH            Output file path (default: report_TIMESTAMP.html)
  --title-limit INTEGER        Maximum title length in characters (default: 60)
  --timeout INTEGER            Request timeout in seconds (default: 10)
  --help                       Show help message
```

### Examples

**Use sitemap only:**
```bash
python src/cli.py https://example.com --mode sitemap
```

**Crawl from homepage (ignore sitemap):**
```bash
python src/cli.py https://example.com --mode crawl
```

**Specify custom output file:**
```bash
python src/cli.py https://example.com --output my_report.html
```

**Custom title length limit:**
```bash
python src/cli.py https://example.com --title-limit 70
```

**Increase timeout for slow sites:**
```bash
python src/cli.py https://example.com --timeout 30
```

## How It Works

### 1. URL Discovery

The tool offers three modes for discovering pages:

- **sitemap**: Reads URLs from `sitemap.xml` (fastest, but requires a sitemap)
- **crawl**: Starts at the homepage and follows all internal links (slower, but comprehensive)
- **both** (default): Tries sitemap first, falls back to crawling if no sitemap is found

### 2. Page Analysis

For each discovered URL, the tool:

1. Fetches the page content
2. Checks HTTP status codes
3. Parses HTML to examine:
   - Page title length
   - Meta description presence and uniqueness
   - Image ALT attributes
   - All links on the page

### 3. Report Generation

Generates a beautiful HTML report with:

- Summary dashboard with key statistics
- Detailed tables for each issue type
- Clickable links for easy navigation
- Color-coded severity indicators
- Responsive design for viewing on any device

## Report Output

The generated HTML report includes:

- **Summary Cards**: Quick overview of total issues found
- **4XX Errors**: Pages returning client error status codes
- **Broken Links**: Links that can't be reached, with the page where they appear
- **Missing ALT Text**: Images lacking accessibility attributes
- **Missing Meta Descriptions**: Pages without meta description tags
- **Duplicate Meta Descriptions**: Groups of pages sharing the same description
- **Long Titles**: Titles exceeding the recommended character limit

## Project Structure

```
website-report-generator/
├── src/
│   ├── __init__.py         # Package initialization
│   ├── cli.py              # Command-line interface
│   ├── scanner.py          # URL discovery (sitemap/crawling)
│   ├── checkers.py         # Issue detection logic
│   └── reporter.py         # HTML report generation
├── templates/
│   └── report.html         # Jinja2 template for reports
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## Requirements

- Python 3.7 or higher
- Dependencies listed in `requirements.txt`:
  - requests - HTTP requests
  - beautifulsoup4 - HTML parsing
  - jinja2 - Report templating
  - click - CLI interface
  - lxml - Fast XML/HTML parsing
  - urllib3 - URL handling
  - tqdm - Progress bars

## Tips for Best Results

1. **Use sitemap mode when available** - It's faster and more reliable if your site has a sitemap
2. **Increase timeout for slow sites** - Use `--timeout 30` or higher for sites with slow response times
3. **Test on staging first** - Run the tool on staging/development sites before production
4. **Run regularly** - Schedule periodic scans to catch issues early
5. **Review broken links carefully** - Some "broken" links might be temporary network issues

## Limitations

- Only scans HTML pages (skips PDFs, images, etc.)
- Follows only internal links (doesn't scan external sites)
- May be rate-limited by aggressive server configurations
- Large sites (1000+ pages) may take significant time to scan

## Troubleshooting

**"No URLs found to scan"**
- Ensure the website is accessible
- Try using `--mode crawl` if sitemap is missing or invalid
- Check if the site blocks automated scrapers

**Timeout errors**
- Increase timeout with `--timeout 30` or higher
- Check your internet connection
- Some sites may be blocking automated requests

**Memory issues on large sites**
- Scan in smaller batches if possible
- Consider using `--mode sitemap` to limit scope

## Contributing

Feel free to submit issues or pull requests for improvements!

## License

This project is provided as-is for website quality analysis and SEO auditing purposes.
