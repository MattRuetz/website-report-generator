# Quick Start Guide

Get up and running with the Website Report Generator in minutes!

## Installation

### Option 1: Automated Setup (Recommended)

```bash
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all required dependencies
- Prepare the tool for use

### Option 2: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running Your First Scan

### Using the Convenience Script

After running setup, the easiest way to use the tool:

```bash
./website-report https://example.com
```

### Using Python Directly

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run the scan
python src/cli.py https://example.com
```

## Common Use Cases

### 1. Quick Site Audit

Scan a site using both sitemap and crawling (recommended):

```bash
./website-report https://yoursite.com
```

### 2. Fast Sitemap-Only Scan

If you have a large site and just want to check URLs in the sitemap:

```bash
./website-report https://yoursite.com --mode sitemap
```

### 3. Full Crawl (No Sitemap)

For sites without a sitemap or to discover unlisted pages:

```bash
./website-report https://yoursite.com --mode crawl
```

### 4. Custom Report Name

Save the report with a specific filename:

```bash
./website-report https://yoursite.com --output mysite_audit.html
```

### 5. Adjust Title Length Limit

If you want to allow longer titles (e.g., 70 characters):

```bash
./website-report https://yoursite.com --title-limit 70
```

## Understanding the Output

The tool will show progress in three steps:

1. **Discovering URLs**: Finding all pages to scan
2. **Checking URLs**: Analyzing each page for issues
3. **Generating Report**: Creating the HTML report

After completion, you'll see:
- Total pages scanned
- Number of issues found
- Breakdown by issue type
- Location of the generated HTML report

## Next Steps

1. Open the generated HTML report in your browser
2. Review the issues found
3. Click on URLs to navigate directly to problem pages
4. Fix the issues on your website
5. Re-run the scan to verify fixes

## Tips

- **Start with sitemap mode** for faster initial scans
- **Use crawl mode** to find pages not in your sitemap
- **Run regularly** (weekly/monthly) to catch new issues
- **Compare reports** over time to track improvements
- **Check different environments** (staging before production)

## Troubleshooting

### Command not found: ./website-report

Make sure the script is executable:
```bash
chmod +x website-report
```

### Virtual environment not found

Run the setup script first:
```bash
./setup.sh
```

### Import errors

Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
```

## Need Help?

See the full [README.md](README.md) for detailed documentation.
