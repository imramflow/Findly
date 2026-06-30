import logging
import re
import socket
from typing import Dict, Any, List
from bs4 import BeautifulSoup
from collections import Counter
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class SEOAnalyzer:
    def __init__(self):
        self.MAX_TITLE_LENGTH = 60
        self.IDEAL_TITLE_LENGTH = 50
        self.MAX_DESCRIPTION_LENGTH = 160
        self.IDEAL_DESCRIPTION_LENGTH = 155

    def analyze(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        if not scraped_data.get('success'):
            return {'success': False, 'error': 'Invalid scraped data'}

        try:
            soup = scraped_data.get('soup')
            if not soup:
                return {'success': False, 'error': 'No parsed HTML'}

            text = scraped_data.get('text', '')
            title = scraped_data.get('title', '')
            description = scraped_data.get('description', '')
            headings = scraped_data.get('headings', {})
            links = scraped_data.get('links', {})
            html = scraped_data.get('html', '')
            url = scraped_data.get('url', '')

            return {
                'success': True,
                'title': self._analyze_title(title),
                'meta_description': self._analyze_description(description),
                'keywords': self._extract_keywords(text),
                'heading_structure': self._analyze_headings(headings),
                'mobile_optimized': self._check_mobile_optimization(soup),
                'internal_links': len(links.get('internal', [])),
                'external_links': len(links.get('external', [])),
                'images': self._analyze_images(scraped_data, soup),
                'structured_data': self._check_structured_data(soup),
                'https': self._check_https(url),
                'canonical': self._check_canonical(soup),
                'social_tags': self._check_social_tags(soup),
                'url_structure': self._analyze_url(url),
                'score': self._calculate_seo_score(title, description, headings, soup, html, url),
                'recommendations': self._generate_recommendations(title, description, headings, soup, text, url, html),
            }

        except Exception as e:
            logger.error(f'SEO analysis error: {e}')
            return {'success': False, 'error': str(e)}

    def _analyze_title(self, title: str) -> Dict[str, Any]:
        return {
            'content': title,
            'length': len(title),
            'ideal_length': 50,
            'issues': self._check_title_issues(title),
        }

    def _analyze_description(self, description: str) -> Dict[str, Any]:
        return {
            'content': description,
            'length': len(description),
            'ideal_length': 155,
            'issues': self._check_description_issues(description),
        }

    def _check_title_issues(self, title: str) -> List[str]:
        issues = []
        if not title:
            issues.append('Missing page title')
        elif len(title) < 30:
            issues.append(f'Title too short ({len(title)} chars, minimum 30)')
        elif len(title) > self.MAX_TITLE_LENGTH:
            issues.append(f'Title too long ({len(title)} chars, max {self.MAX_TITLE_LENGTH})')
        if title and '|' not in title and '-' not in title:
            issues.append('Consider using separators (| or -) in title')
        return issues

    def _check_description_issues(self, description: str) -> List[str]:
        issues = []
        if not description:
            issues.append('Missing meta description')
        elif len(description) < 120:
            issues.append(f'Meta description too short ({len(description)} chars, minimum 120)')
        elif len(description) > self.MAX_DESCRIPTION_LENGTH:
            issues.append(f'Meta description too long ({len(description)} chars, max {self.MAX_DESCRIPTION_LENGTH})')
        return issues

    def _extract_keywords(self, text: str) -> List[Dict[str, Any]]:
        if not text:
            return []

        try:
            text = text.lower()
            stop_words = {
                'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                'of', 'is', 'are', 'be', 'been', 'being', 'have', 'has', 'had',
                'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
                'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i',
                'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who',
                'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both',
                'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
                'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just',
            }

            words = re.findall(r'\b[a-z]{3,}\b', text)
            words = [w for w in words if w not in stop_words]

            word_freq = Counter(words)
            top_keywords = word_freq.most_common(20)

            return [
                {'keyword': word, 'density': f'{(count/len(words)*100):.2f}%'}
                for word, count in top_keywords
            ]

        except Exception as e:
            logger.error(f'Keyword extraction error: {e}')
            return []

    def _analyze_headings(self, headings: Dict[str, list]) -> Dict[str, Any]:
        h1_count = len(headings.get('h1', []))
        h2_count = len(headings.get('h2', []))

        issues = []
        if h1_count == 0:
            issues.append('Missing H1 heading')
        elif h1_count > 1:
            issues.append(f'Multiple H1 headings ({h1_count}) — should have exactly one')

        return {
            'structure': {k: v for k, v in headings.items() if v},
            'h1_count': h1_count,
            'h2_count': h2_count,
            'total_headings': sum(len(v) for v in headings.values()),
            'issues': issues,
        }

    def _check_mobile_optimization(self, soup: BeautifulSoup) -> Dict[str, Any]:
        has_viewport = bool(soup.find('meta', attrs={'name': 'viewport'}))
        has_responsive = bool(
            soup.find('meta', attrs={'name': 'viewport', 'content': re.compile(r'width=device-width', re.I)})
        )
        return {
            'has_viewport': has_viewport,
            'has_responsive': has_responsive,
            'optimized': has_responsive,
        }

    def _analyze_images(self, scraped_data: Dict[str, Any], soup: BeautifulSoup) -> Dict[str, Any]:
        images = scraped_data.get('images', [])
        total = len(images)
        with_alt = sum(1 for img in images if img.get('alt'))
        return {
            'total': total,
            'with_alt': with_alt,
            'without_alt_text': total - with_alt,
            'alt_text_coverage': f'{((total - (total - with_alt)) / total * 100):.0f}%' if total else '0%',
        }

    def _check_structured_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        schema_org = soup.find_all('script', {'type': 'application/ld+json'})
        has_og = bool(soup.find('meta', {'property': 'og:title'}))
        return {
            'schema_org': len(schema_org) > 0,
            'schema_types': [list(json.loads(s.string).keys()) for s in schema_org if s.string][:3] if schema_org else [],
            'open_graph': has_og,
            'twitter_card': bool(soup.find('meta', {'name': 'twitter:card'})),
        }

    def _check_https(self, url: str) -> Dict[str, Any]:
        is_https = url.startswith('https://')
        return {
            'enabled': is_https,
            'secure': is_https,
            'protocol': 'HTTPS' if is_https else 'HTTP',
        }

    def _check_canonical(self, soup: BeautifulSoup) -> Dict[str, Any]:
        link = soup.find('link', {'rel': 'canonical'})
        return {
            'present': link is not None,
            'href': link.get('href', '') if link else None,
        }

    def _check_social_tags(self, soup: BeautifulSoup) -> Dict[str, Any]:
        og_tags = {}
        for meta in soup.find_all('meta', {'property': re.compile(r'^og:')}):
            prop = meta.get('property', '')
            content = meta.get('content', '')
            if prop:
                og_tags[prop] = content

        twitter_tags = {}
        for meta in soup.find_all('meta', {'name': re.compile(r'^twitter:')}):
            name = meta.get('name', '')
            content = meta.get('content', '')
            if name:
                twitter_tags[name] = content

        return {
            'open_graph': {
                'present': bool(og_tags),
                'tags': og_tags,
                'has_image': 'og:image' in og_tags,
                'has_description': 'og:description' in og_tags,
            },
            'twitter_card': {
                'present': bool(twitter_tags),
                'tags': twitter_tags,
            }
        }

    def _analyze_url(self, url: str) -> Dict[str, Any]:
        parsed = urlparse(url)
        path = parsed.path.strip('/')
        segments = [s for s in path.split('/') if s]

        issues = []
        if len(parsed.path) > 100:
            issues.append(f'URL path is long ({len(parsed.path)} chars)')
        if re.search(r'[A-Z]', parsed.path):
            issues.append('URL contains uppercase characters (use lowercase)')
        if '_' in parsed.path:
            issues.append('URL contains underscores (use hyphens instead)')
        if re.search(r'\d{8,}', parsed.path):
            issues.append('URL contains numeric IDs (consider descriptive slugs)')
        if '?sid=' in url or '?id=' in url:
            issues.append('URL uses session IDs or query parameters (not SEO-friendly)')

        return {
            'path': parsed.path,
            'length': len(parsed.path),
            'segments': segments,
            'has_keywords': len(segments) > 0,
            'issues': issues,
        }

    def _calculate_seo_score(self, title: str, description: str, headings: Dict, soup: BeautifulSoup, html: str, url: str) -> float:
        score = 40

        if title:
            score += 10
            if 30 <= len(title) <= self.MAX_TITLE_LENGTH:
                score += 5
            if '|' in title or '-' in title:
                score += 2

        if description:
            score += 10
            if 120 <= len(description) <= self.MAX_DESCRIPTION_LENGTH:
                score += 5

        if headings.get('h1'):
            score += 8
        if headings.get('h2'):
            score += 4

        if soup.find('meta', attrs={'name': 'viewport'}):
            score += 8

        if soup.find('script', {'type': 'application/ld+json'}):
            score += 5

        if soup.find('meta', {'property': 'og:title'}):
            score += 3

        if url.startswith('https://'):
            score += 5

        if soup.find('link', {'rel': 'canonical'}):
            score += 3

        return min(100, max(0, score))

    def _generate_recommendations(self, title, description, headings, soup, text, url, html) -> List[Dict[str, str]]:
        recommendations = []

        if not title:
            recommendations.append({
                'priority': 'high', 'category': 'title',
                'recommendation': 'Add a descriptive page title (50-60 characters)',
                'impact': 'Titles are crucial for search ranking and CTR',
            })
        elif len(title) > self.MAX_TITLE_LENGTH:
            recommendations.append({
                'priority': 'medium', 'category': 'title',
                'recommendation': f'Shorten title to {self.MAX_TITLE_LENGTH} characters',
                'impact': 'Longer titles get truncated in search results (display ~60 chars)',
            })

        if not description:
            recommendations.append({
                'priority': 'high', 'category': 'description',
                'recommendation': 'Add a meta description (120-155 characters)',
                'impact': 'Meta descriptions improve CTR from search results by ~5.8%',
            })

        if not headings.get('h1'):
            recommendations.append({
                'priority': 'high', 'category': 'structure',
                'recommendation': 'Add an H1 heading with main target keyword',
                'impact': 'H1 tags help search engines understand page content hierarchy',
            })
        elif len(headings.get('h1', [])) > 1:
            recommendations.append({
                'priority': 'medium', 'category': 'structure',
                'recommendation': f'Use only one H1 (found {len(headings.get("h1", []))})',
                'impact': 'Multiple H1s dilute topical relevance signals',
            })

        if not soup.find('meta', attrs={'name': 'viewport'}):
            recommendations.append({
                'priority': 'high', 'category': 'mobile',
                'recommendation': 'Add viewport meta tag for mobile optimization',
                'impact': 'Mobile-friendliness is a direct Google ranking factor',
            })

        if not soup.find('script', {'type': 'application/ld+json'}):
            recommendations.append({
                'priority': 'medium', 'category': 'structure',
                'recommendation': 'Add Schema.org structured data (JSON-LD)',
                'impact': 'Enables rich snippets and knowledge panels in search results',
            })

        if not url.startswith('https://'):
            recommendations.append({
                'priority': 'high', 'category': 'security',
                'recommendation': 'Migrate from HTTP to HTTPS',
                'impact': 'HTTPS is a confirmed ranking signal and required for HTTP/2',
            })

        if not soup.find('link', {'rel': 'canonical'}):
            recommendations.append({
                'priority': 'medium', 'category': 'structure',
                'recommendation': 'Add a canonical URL tag to prevent duplicate content issues',
                'impact': 'Canonical tags consolidate ranking signals to the preferred URL',
            })

        if not soup.find('meta', {'property': 'og:title'}):
            recommendations.append({
                'priority': 'low', 'category': 'social',
                'recommendation': 'Add Open Graph meta tags for better social sharing',
                'impact': 'OG tags control how content appears when shared on social media',
            })

        return recommendations[:6]
