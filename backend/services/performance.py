import logging
import re
from typing import Dict, Any
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class PerformanceAnalyzer:
    def __init__(self):
        self.GOOD_THRESHOLD = 90
        self.NEEDS_IMPROVEMENT_THRESHOLD = 50

    def analyze(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        if not scraped_data.get('success'):
            return {'success': False, 'error': 'Invalid scraped data'}

        try:
            soup = scraped_data.get('soup')
            html = scraped_data.get('html', '')
            images = scraped_data.get('images', [])
            headers = scraped_data.get('headers', {})

            return {
                'success': True,
                'page_size': self._analyze_page_size(html, images),
                'image_optimization': self._analyze_image_optimization(images),
                'resource_optimization': self._analyze_resources(soup),
                'core_web_vitals_estimate': self._estimate_core_web_vitals(soup, html),
                'compression': self._check_compression(headers),
                'render_blocking': self._check_render_blocking(soup),
                'request_count': self._count_requests(soup),
                'recommendations': self._generate_performance_recommendations(soup, html, images, headers),
                'score': self._calculate_performance_score(soup, html, images, headers),
            }

        except Exception as e:
            logger.error(f'Performance analysis error: {e}')
            return {'success': False, 'error': str(e)}

    def _analyze_page_size(self, html: str, images: list) -> Dict[str, Any]:
        html_size_kb = len(html.encode('utf-8')) / 1024
        estimated_image_kb = len(images) * 50
        total_kb = html_size_kb + estimated_image_kb

        issue = None
        if total_kb > 3000:
            issue = 'Large page'
        elif total_kb > 1000:
            issue = 'Moderate size'

        return {
            'html_size_kb': round(html_size_kb, 2),
            'estimated_image_size_kb': estimated_image_kb,
            'total_size_mb': round(total_kb / 1024, 2),
            'total_size_kb': round(total_kb, 1),
            'issue': issue,
        }

    def _analyze_image_optimization(self, images: list) -> Dict[str, Any]:
        if not images:
            return {'total_images': 0, 'with_alt': 0, 'score': 0, 'issue': 'No images found'}

        with_alt = sum(1 for img in images if img.get('alt'))
        score = int((with_alt / len(images)) * 100) if images else 0

        return {
            'total_images': len(images),
            'with_alt': with_alt,
            'without_alt': len(images) - with_alt,
            'alt_coverage': f'{score}%',
            'score': score,
        }

    def _analyze_resources(self, soup: BeautifulSoup) -> Dict[str, Any]:
        css_count = len(soup.find_all('link', {'rel': 'stylesheet'}))
        js_count = len(soup.find_all('script', {'src': True}))
        inline_js = len(soup.find_all('script', {'src': False}))
        font_count = len([l for l in soup.find_all('link') if 'font' in (l.get('rel', [''])[0] or '')])

        issues = []
        if css_count > 5:
            issues.append(f'{css_count} CSS files (combine/minify to reduce requests)')
        if js_count > 5:
            issues.append(f'{js_count} JS files (combine/minify or use code splitting)')
        if inline_js > 3:
            issues.append(f'{inline_js} inline scripts (move to external files)')

        return {
            'css_files': css_count,
            'js_files': js_count,
            'inline_scripts': inline_js,
            'font_files': font_count,
            'total_resources': css_count + js_count + font_count,
            'issues': issues,
        }

    def _check_compression(self, headers: Dict[str, str]) -> Dict[str, Any]:
        content_encoding = headers.get('Content-Encoding', '')
        transfer_encoding = headers.get('Transfer-Encoding', '')

        if content_encoding:
            return {
                'enabled': True,
                'type': content_encoding,
                'note': 'Content is compressed',
            }
        return {
            'enabled': False,
            'type': None,
            'note': 'No compression detected — enable gzip or brotli',
        }

    def _check_render_blocking(self, soup: BeautifulSoup) -> Dict[str, Any]:
        blocking = []

        for link in soup.find_all('link', {'rel': 'stylesheet'}):
            href = link.get('href', '')
            if href and 'print' not in (link.get('media', '')):
                blocking.append(f'CSS: {href[:60]}')

        for script in soup.find_all('script', {'src': True}):
            if not script.get('async') and not script.get('defer'):
                src = script.get('src', '')
                if src:
                    blocking.append(f'JS: {src[:60]}')

        return {
            'render_blocking_resources': len(blocking),
            'resources': blocking[:10],
            'has_blocking_js': any('JS:' in r for r in blocking),
            'has_blocking_css': any('CSS:' in r for r in blocking),
        }

    def _count_requests(self, soup: BeautifulSoup) -> Dict[str, Any]:
        css = len(soup.find_all('link', {'rel': 'stylesheet'}))
        js = len(soup.find_all('script', {'src': True}))
        images = len(soup.find_all('img'))
        fonts = len([l for l in soup.find_all('link') if 'font' in (l.get('rel', [''])[0] or '')])
        total = css + js + images + fonts

        return {
            'css_requests': css,
            'js_requests': js,
            'image_requests': images,
            'font_requests': fonts,
            'total_requests': total,
        }

    def _estimate_core_web_vitals(self, soup: BeautifulSoup, html: str) -> Dict[str, Any]:
        html_size = len(html.encode('utf-8')) / 1024
        lcp_estimate = min(4000, int((html_size / 100) * 1000))

        cls_estimate = self._estimate_cls(soup)

        js_count = len(soup.find_all('script', {'src': True}))
        fid_estimate = min(300, int((js_count / 5) * 100))

        return {
            'lcp': {
                'estimate_ms': lcp_estimate,
                'rating': 'good' if lcp_estimate < 2500 else 'needs_improvement',
                'note': 'Estimated from page size',
            },
            'fid': {
                'estimate_ms': fid_estimate,
                'rating': 'good' if fid_estimate < 100 else 'needs_improvement',
                'note': 'Estimated from JS count',
            },
            'cls': {
                'estimate': cls_estimate,
                'rating': 'good' if cls_estimate < 0.1 else 'needs_improvement',
                'note': 'Estimated from layout analysis',
            },
        }

    def _estimate_cls(self, soup: BeautifulSoup) -> float:
        issues = 0.0
        images_without_dims = sum(
            1 for img in soup.find_all('img')
            if not img.get('width') and not img.get('height')
        )
        issues += images_without_dims * 0.01
        if soup.find('iframe'):
            issues += 0.05
        return min(0.25, issues)

    def _generate_performance_recommendations(self, soup, html, images, headers) -> list:
        recommendations = []

        html_size = len(html.encode('utf-8')) / 1024
        if html_size > 500:
            recommendations.append({
                'priority': 'high' if html_size > 1000 else 'medium',
                'category': 'size',
                'recommendation': f'Reduce HTML size from {int(html_size)}KB (target: <500KB)',
                'impact': 'Smaller pages load faster and improve LCP scores',
            })

        images_without_alt = sum(1 for img in images if not img.get('alt'))
        if images_without_alt > 0:
            recommendations.append({
                'priority': 'medium', 'category': 'images',
                'recommendation': f'Add alt text to {images_without_alt} images',
                'impact': 'Improves accessibility, SEO, and image search rankings',
            })

        css_count = len(soup.find_all('link', {'rel': 'stylesheet'}))
        if css_count > 3:
            recommendations.append({
                'priority': 'medium', 'category': 'resources',
                'recommendation': f'Combine/minify {css_count} CSS files',
                'impact': 'Reduces HTTP requests and improves load time',
            })

        images_without_dims = sum(
            1 for img in soup.find_all('img')
            if not img.get('width') and not img.get('height')
        )
        if images_without_dims > 0:
            recommendations.append({
                'priority': 'high', 'category': 'layout',
                'recommendation': f'Add width/height to {images_without_dims} images',
                'impact': 'Prevents layout shift (improves CLS score)',
            })

        content_encoding = headers.get('Content-Encoding', '')
        if not content_encoding:
            recommendations.append({
                'priority': 'high', 'category': 'compression',
                'recommendation': 'Enable gzip or Brotli compression',
                'impact': 'Reduces transfer size by 60-80%, improves load speed',
            })

        blocking_js = [
            s.get('src', '') for s in soup.find_all('script', {'src': True})
            if not s.get('async') and not s.get('defer')
        ]
        if blocking_js:
            recommendations.append({
                'priority': 'medium', 'category': 'render-blocking',
                'recommendation': f'Add async/defer to {len(blocking_js)} JavaScript files',
                'impact': 'Eliminates render-blocking resources (improves FCP)',
            })

        return recommendations[:6]

    def _calculate_performance_score(self, soup, html, images, headers) -> float:
        score = 50

        html_size = len(html.encode('utf-8')) / 1024
        if html_size < 100:
            score += 15
        elif html_size < 500:
            score += 10
        elif html_size < 1000:
            score += 5

        if images:
            with_alt = sum(1 for img in images if img.get('alt'))
            alt_score = (with_alt / len(images)) * 10
            score += alt_score

        css_count = len(soup.find_all('link', {'rel': 'stylesheet'}))
        js_count = len(soup.find_all('script', {'src': True}))
        resource_bonus = max(0, 10 - (max(css_count, js_count)))
        score += min(10, resource_bonus)

        images_with_dims = sum(1 for img in soup.find_all('img') if img.get('width') and img.get('height'))
        total_images = len(soup.find_all('img'))
        if total_images > 0 and (images_with_dims / total_images) > 0.7:
            score += 5
        elif total_images > 0:
            score += (images_with_dims / total_images) * 5

        if headers.get('Content-Encoding', ''):
            score += 5

        blocking_resources = sum(
            1 for s in soup.find_all('script', {'src': True})
            if not s.get('async') and not s.get('defer')
        )
        score += max(0, 5 - blocking_resources)

        return min(100, max(0, score))
