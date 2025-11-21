"""
Website scanner module for discovering URLs via sitemap or crawling.
"""
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import Set, List, Optional
import xml.etree.ElementTree as ET
from tqdm import tqdm


class WebsiteScanner:
    """Discovers URLs on a website via sitemap or crawling."""

    def __init__(self, base_url: str, timeout: int = 10):
        """
        Initialize the scanner.

        Args:
            base_url: The base URL of the website to scan
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.domain = urlparse(base_url).netloc
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; WebsiteReportGenerator/1.0)'
        })

    def discover_urls(self, mode: str = 'both') -> Set[str]:
        """
        Discover URLs using the specified mode.

        Args:
            mode: 'sitemap', 'crawl', or 'both'

        Returns:
            Set of discovered URLs
        """
        urls = set()

        if mode in ['sitemap', 'both']:
            print("Attempting to discover URLs from sitemap...")
            sitemap_urls = self._get_urls_from_sitemap()
            if sitemap_urls:
                urls.update(sitemap_urls)
                print(f"Found {len(sitemap_urls)} URLs from sitemap")

        if mode in ['crawl', 'both']:
            if mode == 'both' and not urls:
                print("Sitemap not found, falling back to crawling...")
            else:
                print("Crawling website for URLs...")

            crawled_urls = self._crawl_website()
            urls.update(crawled_urls)
            print(f"Found {len(crawled_urls)} URLs from crawling")

        return urls

    def _get_urls_from_sitemap(self) -> Set[str]:
        """
        Extract URLs from sitemap.xml.

        Returns:
            Set of URLs found in sitemap
        """
        urls = set()
        sitemap_urls = [
            f"{self.base_url}/sitemap.xml",
            f"{self.base_url}/sitemap_index.xml",
            f"{self.base_url}/sitemap-index.xml"
        ]

        for sitemap_url in sitemap_urls:
            try:
                response = self.session.get(sitemap_url, timeout=self.timeout)
                if response.status_code == 200:
                    urls.update(self._parse_sitemap(response.content))
                    break
            except Exception:
                continue

        return urls

    def _parse_sitemap(self, content: bytes) -> Set[str]:
        """
        Parse sitemap XML content.

        Args:
            content: XML content of the sitemap

        Returns:
            Set of URLs from sitemap
        """
        urls = set()

        try:
            root = ET.fromstring(content)
            # Handle sitemap namespace
            namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}

            # Check if this is a sitemap index
            sitemaps = root.findall('ns:sitemap/ns:loc', namespace)
            if sitemaps:
                # This is a sitemap index, fetch each sitemap
                for sitemap in sitemaps:
                    try:
                        response = self.session.get(sitemap.text, timeout=self.timeout)
                        if response.status_code == 200:
                            urls.update(self._parse_sitemap(response.content))
                    except Exception:
                        continue
            else:
                # This is a regular sitemap
                loc_elements = root.findall('ns:url/ns:loc', namespace)
                for loc in loc_elements:
                    urls.add(loc.text)
        except Exception:
            pass

        return urls

    def _crawl_website(self) -> Set[str]:
        """
        Crawl the website starting from base URL.

        Returns:
            Set of discovered URLs
        """
        visited = set()
        to_visit = {self.base_url}

        with tqdm(desc="Crawling pages", unit="page") as pbar:
            while to_visit:
                url = to_visit.pop()

                if url in visited:
                    continue

                visited.add(url)
                pbar.update(1)

                try:
                    response = self.session.get(url, timeout=self.timeout)
                    if response.status_code == 200 and 'text/html' in response.headers.get('Content-Type', ''):
                        links = self._extract_links(url, response.text)
                        to_visit.update(links - visited)
                except Exception:
                    continue

        return visited

    def _extract_links(self, current_url: str, html: str) -> Set[str]:
        """
        Extract internal links from HTML.

        Args:
            current_url: The URL of the current page
            html: HTML content of the page

        Returns:
            Set of internal links found on the page
        """
        links = set()
        soup = BeautifulSoup(html, 'lxml')

        for anchor in soup.find_all('a', href=True):
            href = anchor['href']
            absolute_url = urljoin(current_url, href)

            # Only include URLs from the same domain
            if self._is_internal_url(absolute_url):
                # Remove fragment
                absolute_url = absolute_url.split('#')[0]
                links.add(absolute_url)

        return links

    def _is_internal_url(self, url: str) -> bool:
        """
        Check if URL is internal to the website.

        Args:
            url: URL to check

        Returns:
            True if URL is internal, False otherwise
        """
        parsed = urlparse(url)
        return parsed.netloc == self.domain and parsed.scheme in ['http', 'https']
