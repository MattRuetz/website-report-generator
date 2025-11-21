#!/usr/bin/env python3
"""
Command-line interface for the Website Report Generator.
"""
import click
from pathlib import Path
from datetime import datetime
from scanner import WebsiteScanner
from checkers import WebsiteChecker
from reporter import ReportGenerator


@click.command()
@click.argument('url')
@click.option(
    '--mode',
    type=click.Choice(['sitemap', 'crawl', 'both'], case_sensitive=False),
    default='both',
    help='URL discovery mode: sitemap, crawl, or both (default: both)'
)
@click.option(
    '--output',
    '-o',
    default=None,
    help='Output file path (default: report_TIMESTAMP.html in current directory)'
)
@click.option(
    '--title-limit',
    default=60,
    type=int,
    help='Maximum acceptable title length in characters (default: 60)'
)
@click.option(
    '--timeout',
    default=10,
    type=int,
    help='Request timeout in seconds (default: 10)'
)
def main(url: str, mode: str, output: str, title_limit: int, timeout: int):
    """
    Website Report Generator - Scan a website and generate a quality report.

    URL: The base URL of the website to scan (e.g., https://example.com)

    \b
    Examples:
        website-report https://example.com
        website-report https://example.com --mode sitemap
        website-report https://example.com --mode crawl --output report.html
        website-report https://example.com --title-limit 70
    """
    # Ensure URL has a protocol
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    click.echo(click.style(f"\n🔍 Website Report Generator", fg='blue', bold=True))
    click.echo(f"Target: {url}")
    click.echo(f"Mode: {mode}")
    click.echo(f"Title limit: {title_limit} characters\n")

    try:
        # Step 1: Discover URLs
        click.echo(click.style("Step 1: Discovering URLs...", fg='cyan', bold=True))
        scanner = WebsiteScanner(url, timeout=timeout)
        urls = scanner.discover_urls(mode=mode)

        if not urls:
            click.echo(click.style("\n❌ Error: No URLs found to scan!", fg='red', bold=True))
            return

        click.echo(click.style(f"\n✓ Found {len(urls)} URLs to check\n", fg='green'))

        # Step 2: Check URLs for issues
        click.echo(click.style("Step 2: Checking URLs for issues...", fg='cyan', bold=True))
        checker = WebsiteChecker(timeout=timeout)
        issues = checker.check_urls(urls, title_length_limit=title_limit)

        # Step 3: Generate report
        click.echo(click.style("\nStep 3: Generating HTML report...", fg='cyan', bold=True))

        # Determine output path
        if output is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output = f"report_{timestamp}.html"

        generator = ReportGenerator()
        report_path = generator.generate_report(
            website_url=url,
            issues=issues,
            output_path=output,
            scan_mode=mode,
            title_limit=title_limit
        )

        # Display summary
        click.echo(click.style("\n" + "="*60, fg='green'))
        click.echo(click.style("✓ Scan Complete!", fg='green', bold=True))
        click.echo(click.style("="*60, fg='green'))
        click.echo(f"\nReport saved to: {click.style(report_path, fg='blue', bold=True)}")

        # Issue summary
        total_issues = sum([
            len(issues['4xx_errors']),
            len(issues['broken_links']),
            len(issues['missing_alt_text']),
            len(issues['missing_meta_description']),
            len(issues['duplicate_meta_descriptions']),
            len(issues['too_long_title'])
        ])

        click.echo(f"\nPages scanned: {click.style(str(issues['checked_urls']), fg='cyan', bold=True)}")
        click.echo(f"Total issues found: {click.style(str(total_issues), fg='yellow', bold=True)}")

        if total_issues == 0:
            click.echo(click.style("\n🎉 No issues found! Your website looks great!", fg='green', bold=True))
        else:
            click.echo("\n📊 Issue breakdown:")
            if issues['4xx_errors']:
                click.echo(f"  • 4XX Errors: {click.style(str(len(issues['4xx_errors'])), fg='red')}")
            if issues['broken_links']:
                click.echo(f"  • Broken Links: {click.style(str(len(issues['broken_links'])), fg='red')}")
            if issues['missing_alt_text']:
                click.echo(f"  • Missing ALT Text: {click.style(str(len(issues['missing_alt_text'])), fg='yellow')}")
            if issues['missing_meta_description']:
                click.echo(f"  • Missing Meta Description: {click.style(str(len(issues['missing_meta_description'])), fg='yellow')}")
            if issues['duplicate_meta_descriptions']:
                click.echo(f"  • Duplicate Meta Descriptions: {click.style(str(len(issues['duplicate_meta_descriptions'])), fg='yellow')}")
            if issues['too_long_title']:
                click.echo(f"  • Too Long Titles: {click.style(str(len(issues['too_long_title'])), fg='yellow')}")

        click.echo(f"\nOpen the report in your browser to see details.\n")

    except KeyboardInterrupt:
        click.echo(click.style("\n\n❌ Scan interrupted by user", fg='red', bold=True))
    except Exception as e:
        click.echo(click.style(f"\n❌ Error: {str(e)}", fg='red', bold=True))
        raise


if __name__ == '__main__':
    main()
