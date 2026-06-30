import logging
import time
from typing import Optional, Dict, Any
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)

TIMEOUT = 30
MAX_RETRIES = 3
BACKOFF_FACTOR = 0.3


class Scraper:
    def __init__(self, timeout: int = TIMEOUT):
        self.timeout = timeout
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        session = requests.Session()

        retry_strategy = Retry(
            total=MAX_RETRIES,
            backoff_factor=BACKOFF_FACTOR,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        session.headers.update({'User-Agent': USER_AGENT})
        return session

    def fetch(self, url: str) -> Optional[Dict[str, Any]]:
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            response = self.session.get(
                url,
                timeout=self.timeout,
                allow_redirects=True,
                verify=True,
            )
            response.raise_for_status()

            content_type = response.headers.get('content-type', '').lower()
            if 'text/html' not in content_type:
                logger.warning(f'Non-HTML content type: {content_type}')
                return None

            return {
                'html': response.text,
                'headers': dict(response.headers),
                'status_code': response.status_code,
                'url': response.url,
            }

        except requests.RequestException as e:
            logger.error(f'Error fetching {url}: {e}')
            return None

    def parse(self, html: str) -> Optional[BeautifulSoup]:
        try:
            return BeautifulSoup(html, 'html.parser')
        except Exception as e:
            logger.error(f'Error parsing HTML: {e}')
            return None

    def scrape(self, url: str) -> Dict[str, Any]:
        result = self.fetch(url)
        if not result:
            return {'success': False, 'error': 'Failed to fetch website', 'url': url}

        html = result['html']
        headers = result['headers']
        final_url = result['url']

        soup = self.parse(html)
        if not soup:
            return {'success': False, 'error': 'Failed to parse HTML', 'url': url}

        try:
            data = {
                'success': True,
                'url': final_url,
                'html': html,
                'soup': soup,
                'headers': headers,
                'status_code': result['status_code'],
                'title': self._extract_title(soup),
                'description': self._extract_meta_description(soup),
                'keywords': self._extract_keywords(soup),
                'headings': self._extract_headings(soup),
                'text': self._extract_text(soup),
                'images': self._extract_images(soup, final_url),
                'links': self._extract_links(soup, final_url),
                'scripts': self._extract_scripts(soup),
            }
            return data

        except Exception as e:
            logger.error(f'Error extracting data: {e}')
            return {'success': False, 'error': f'Error extracting data: {str(e)}', 'url': url}

    def _extract_title(self, soup: BeautifulSoup) -> str:
        try:
            title_tag = soup.find('title')
            return title_tag.string if title_tag else ''
        except Exception:
            return ''

    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        try:
            meta = soup.find('meta', attrs={'name': 'description'})
            return meta.get('content', '') if meta else ''
        except Exception:
            return ''

    def _extract_keywords(self, soup: BeautifulSoup) -> list:
        try:
            meta = soup.find('meta', attrs={'name': 'keywords'})
            if meta:
                keywords = meta.get('content', '').split(',')
                return [k.strip() for k in keywords if k.strip()]
            return []
        except Exception:
            return []

    def _extract_headings(self, soup: BeautifulSoup) -> Dict[str, list]:
        try:
            headings = {'h1': [], 'h2': [], 'h3': [], 'h4': [], 'h5': [], 'h6': []}
            for level in headings.keys():
                elements = soup.find_all(level)
                headings[level] = [h.get_text(strip=True) for h in elements]
            return headings
        except Exception:
            return {}

    def _extract_text(self, soup: BeautifulSoup) -> str:
        try:
            for script in soup(['script', 'style', 'noscript']):
                script.decompose()
            text = soup.get_text(separator=' ', strip=True)
            return ' '.join(text.split())
        except Exception:
            return ''

    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> list:
        try:
            images = []
            for img in soup.find_all('img'):
                src = img.get('src', '')
                alt = img.get('alt', '')
                if src:
                    images.append({
                        'src': urljoin(base_url, src),
                        'alt': alt,
                        'title': img.get('title', ''),
                        'width': img.get('width', ''),
                        'height': img.get('height', ''),
                    })
            return images[:50]
        except Exception:
            return []

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> Dict[str, list]:
        try:
            domain = urlparse(base_url).netloc
            internal = []
            external = []

            for link in soup.find_all('a', href=True):
                href = link.get('href', '').strip()
                if not href:
                    continue

                url = urljoin(base_url, href)
                link_data = {'url': url, 'text': link.get_text(strip=True)}

                if urlparse(url).netloc == domain:
                    internal.append(link_data)
                elif url.startswith('http'):
                    external.append(link_data)

            return {'internal': internal[:100], 'external': external[:100]}
        except Exception:
            return {'internal': [], 'external': []}

    def _extract_scripts(self, soup: BeautifulSoup) -> list:
        try:
            return [s.get('src', '') for s in soup.find_all('script', src=True) if s.get('src')][:50]
        except Exception:
            return []

    def close(self):
        if self.session:
            self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
