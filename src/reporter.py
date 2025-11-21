"""
HTML report generator for website scan results.
"""
from jinja2 import Environment, FileSystemLoader
from datetime import datetime
from pathlib import Path
from typing import Dict


class ReportGenerator:
    """Generates HTML reports from scan results."""

    def __init__(self, template_dir: str = None):
        """
        Initialize the report generator.

        Args:
            template_dir: Path to template directory
        """
        if template_dir is None:
            # Default to templates directory relative to this file
            template_dir = Path(__file__).parent.parent / 'templates'

        self.env = Environment(loader=FileSystemLoader(str(template_dir)))

    def generate_report(
        self,
        website_url: str,
        issues: Dict,
        output_path: str,
        scan_mode: str = 'both',
        title_limit: int = 60
    ) -> str:
        """
        Generate an HTML report from scan results.

        Args:
            website_url: The base URL that was scanned
            issues: Dictionary of issues found
            output_path: Path where the report should be saved
            scan_mode: The scan mode used ('sitemap', 'crawl', or 'both')
            title_limit: The title length limit used

        Returns:
            Path to the generated report file
        """
        # Calculate statistics
        stats = {
            'checked_urls': issues['checked_urls'],
            'broken_links': len(issues['broken_links']),
            'errors_4xx': len(issues['4xx_errors']),
            'missing_alt': len(issues['missing_alt_text']),
            'missing_meta': len(issues['missing_meta_description']),
            'duplicate_meta': len(issues['duplicate_meta_descriptions']),
            'long_titles': len(issues['too_long_title'])
        }

        # Prepare template data
        template_data = {
            'website_url': website_url,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'scan_mode': scan_mode,
            'stats': stats,
            'issues': issues,
            'title_limit': title_limit
        }

        # Load and render template
        template = self.env.get_template('report.html')
        html_content = template.render(**template_data)

        # Write to file
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(html_content, encoding='utf-8')

        return str(output_file)
