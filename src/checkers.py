"""
Checkers for various website quality issues.
"""
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Set, Tuple
from urllib.parse import urljoin, urlparse
from collections import defaultdict
from tqdm import tqdm


class WebsiteChecker:
    """Performs various checks on website pages."""

    def __init__(self, timeout: int = 10):
        """
        Initialize the checker.

        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; WebsiteReportGenerator/1.0)'
        })

    def check_urls(self, urls: Set[str], title_length_limit: int = 60) -> Dict:
        """
        Check all URLs for various issues.

        Args:
            urls: Set of URLs to check
            title_length_limit: Maximum acceptable title length

        Returns:
            Dictionary containing all found issues
        """
        issues = {
            'broken_links': [],
            '4xx_errors': [],
            'missing_alt_text': [],
            'missing_meta_description': [],
            'duplicate_meta_descriptions': [],
            'too_long_title': [],
            'checked_urls': 0,
            'total_urls': len(urls)
        }

        meta_descriptions = defaultdict(list)

        print(f"\nChecking {len(urls)} URLs for issues...")

        for url in tqdm(urls, desc="Checking pages", unit="page"):
            try:
                response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
                issues['checked_urls'] += 1

                # Check for 4XX errors
                if 400 <= response.status_code < 500:
                    issues['4xx_errors'].append({
                        'url': url,
                        'status_code': response.status_code
                    })
                    continue

                if response.status_code != 200:
                    continue

                # Only parse HTML pages
                content_type = response.headers.get('Content-Type', '')
                if 'text/html' not in content_type:
                    continue

                soup = BeautifulSoup(response.text, 'lxml')

                # Check for images without ALT text
                missing_alt = self._check_missing_alt(url, soup)
                issues['missing_alt_text'].extend(missing_alt)

                # Check for missing meta description
                meta_desc = self._check_meta_description(url, soup)
                if meta_desc is None:
                    issues['missing_meta_description'].append({'url': url})
                else:
                    meta_descriptions[meta_desc].append(url)

                # Check for too long title
                title_issue = self._check_title_length(url, soup, title_length_limit)
                if title_issue:
                    issues['too_long_title'].append(title_issue)

                # Check for broken links on this page
                broken = self._check_broken_links(url, soup)
                issues['broken_links'].extend(broken)

            except Exception as e:
                # If we can't fetch the page, it might be broken
                issues['broken_links'].append({
                    'url': url,
                    'error': str(e)
                })

        # Find duplicate meta descriptions
        for desc, urls_list in meta_descriptions.items():
            if len(urls_list) > 1:
                issues['duplicate_meta_descriptions'].append({
                    'description': desc,
                    'urls': urls_list,
                    'count': len(urls_list)
                })

        return issues

    def _check_missing_alt(self, url: str, soup: BeautifulSoup) -> List[Dict]:
        """Check for images without ALT text."""
        issues = []

        for img in soup.find_all('img'):
            alt = img.get('alt', '').strip()
            src = img.get('src', '')

            if not alt:
                issues.append({
                    'url': url,
                    'image_src': urljoin(url, src)
                })

        return issues

    def _check_meta_description(self, url: str, soup: BeautifulSoup) -> str:
        """Check for meta description and return its content."""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if not meta_desc:
            return None

        content = meta_desc.get('content', '').strip()
        return content if content else None

    def _check_title_length(self, url: str, soup: BeautifulSoup, limit: int) -> Dict:
        """Check if title is too long."""
        title_tag = soup.find('title')

        if title_tag:
            title = title_tag.get_text().strip()
            if len(title) > limit:
                return {
                    'url': url,
                    'title': title,
                    'length': len(title),
                    'limit': limit
                }

        return None

    def _check_broken_links(self, page_url: str, soup: BeautifulSoup) -> List[Dict]:
        """Check for broken links on a page."""
        issues = []
        checked_links = set()

        for anchor in soup.find_all('a', href=True):
            href = anchor['href']
            absolute_url = urljoin(page_url, href)

            # Skip fragments, mailto, tel, javascript, etc.
            if absolute_url.startswith(('#', 'mailto:', 'tel:', 'javascript:')):
                continue

            # Remove fragment for checking
            check_url = absolute_url.split('#')[0]

            # Skip if already checked
            if check_url in checked_links:
                continue

            checked_links.add(check_url)

            try:
                # HEAD request is faster than GET
                response = self.session.head(check_url, timeout=self.timeout, allow_redirects=True)

                # Some servers don't support HEAD, try GET
                if response.status_code == 405:
                    response = self.session.get(check_url, timeout=self.timeout, allow_redirects=True)

                if response.status_code >= 400:
                    issues.append({
                        'page_url': page_url,
                        'broken_link': check_url,
                        'status_code': response.status_code,
                        'link_text': anchor.get_text().strip()[:100]
                    })
            except Exception as e:
                issues.append({
                    'page_url': page_url,
                    'broken_link': check_url,
                    'error': str(e)[:100],
                    'link_text': anchor.get_text().strip()[:100]
                })

        return issues
