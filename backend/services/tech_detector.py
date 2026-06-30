import logging
import re
import socket
from typing import Dict, Any, List
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class TechDetector:
    """Detect technologies used by websites"""

    def __init__(self):
        self.tech_patterns = self._init_patterns()

    def analyze(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        if not scraped_data.get('success'):
            return {'success': False, 'error': 'Invalid scraped data'}

        try:
            soup = scraped_data.get('soup')
            html = scraped_data.get('html', '')
            headers = scraped_data.get('headers', {})
            url = scraped_data.get('url', '')

            cms = self._detect_cms(soup, html)
            frameworks = self._detect_frameworks(soup, html)
            js_libraries = self._detect_js_libraries(soup, html)
            analytics = self._detect_analytics(soup, html)
            cdns = self._detect_cdns(soup, html)
            servers = self._detect_servers(headers, soup)
            hosting = self._detect_hosting(headers, html, url)
            other_tools = self._detect_other_tools(soup, html)

            all_detected = list(set(
                cms + frameworks + js_libraries + analytics + cdns + other_tools
            ))

            return {
                'success': True,
                'cms': cms,
                'frameworks': frameworks,
                'javascript_libraries': js_libraries,
                'analytics': analytics,
                'cdns': cdns,
                'servers': servers,
                'hosting': hosting,
                'other_tools': other_tools,
                'summary': {
                    'total_technologies': len(all_detected),
                    'categories': {
                        'cms': len(cms),
                        'frameworks': len(frameworks),
                        'libraries': len(js_libraries),
                        'analytics': len(analytics),
                        'cdns': len(cdns),
                    }
                },
                'score': self._calculate_score(all_detected),
                'recommendations': self._generate_recommendations(
                    cms, frameworks, js_libraries, analytics
                ),
            }

        except Exception as e:
            logger.error(f'Tech detection error: {e}')
            return {'success': False, 'error': str(e), 'score': 0}

    def _calculate_score(self, all_detected: List[str]) -> float:
        if not all_detected:
            return 10
        count = len(all_detected)
        if count >= 10:
            return 95
        if count >= 7:
            return 85
        if count >= 5:
            return 75
        if count >= 3:
            return 60
        return 40

    def _generate_recommendations(self, cms, frameworks, js_libs, analytics) -> list:
        recs = []
        if not cms:
            recs.append({
                'priority': 'low',
                'category': 'cms',
                'recommendation': 'CMS not detected — consider using a known CMS for easier maintenance',
                'impact': 'CMS provides structure and plugins for SEO, performance, and security'
            })
        if not analytics:
            recs.append({
                'priority': 'medium',
                'category': 'analytics',
                'recommendation': 'No analytics tools detected — add Google Analytics or similar',
                'impact': 'Analytics are essential for tracking visitor behavior and conversion'
            })
        if len(frameworks) == 0 and len(js_libs) == 0:
            recs.append({
                'priority': 'low',
                'category': 'frameworks',
                'recommendation': 'No JavaScript frameworks detected — consider React, Vue, or Next.js',
                'impact': 'Modern frameworks improve developer productivity and user experience'
            })
        if len(recs) > 3:
            recs = recs[:3]
        return recs

    def _init_patterns(self) -> Dict[str, List[Dict[str, str]]]:
        return {
            'cms': [
                {'pattern': r'wp-content|wordpress|wp-includes|wp-json', 'name': 'WordPress'},
                {'pattern': r'joomla|com_content', 'name': 'Joomla'},
                {'pattern': r'drupal|drupal\.js', 'name': 'Drupal'},
                {'pattern': r'magento|mage\b', 'name': 'Magento'},
                {'pattern': r'shopify|cdn\.shopify', 'name': 'Shopify'},
                {'pattern': r'wix\.com|wixstatic', 'name': 'Wix'},
                {'pattern': r'squarespace|static[12]\.squarespace', 'name': 'Squarespace'},
                {'pattern': r'webflow', 'name': 'Webflow'},
                {'pattern': r'ghost|ghost\.org', 'name': 'Ghost'},
                {'pattern': r'strapi', 'name': 'Strapi'},
                {'pattern': r'sanity', 'name': 'Sanity'},
                {'pattern': r'contentful', 'name': 'Contentful'},
                {'pattern': r'typo3', 'name': 'TYPO3'},
                {'pattern': r'umbraco', 'name': 'Umbraco'},
                {'pattern': r'concrete5|c5:', 'name': 'Concrete5'},
                {'pattern': r'prestashop', 'name': 'PrestaShop'},
                {'pattern': r'wixstores|wix-ecommerce', 'name': 'Wix Stores'},
            ],
            'frameworks': [
                {'pattern': r'react|react-dom|ReactDOM|__REACT', 'name': 'React'},
                {'pattern': r'vue[\s.]|__VUE__|vue-router|nuxt', 'name': 'Vue.js'},
                {'pattern': r'angular|ng-app|ng-controller', 'name': 'Angular'},
                {'pattern': r'next\.js|__NEXT_DATA__|next/|next\.config', 'name': 'Next.js'},
                {'pattern': r'gatsby|__GATSBY', 'name': 'Gatsby'},
                {'pattern': r'svelte|__SVELTE', 'name': 'Svelte'},
                {'pattern': r'nuxr|nuxt-', 'name': 'Nuxt.js'},
                {'pattern': r'ember|ember-cli', 'name': 'Ember.js'},
                {'pattern': r'backbone\.js|Backbone', 'name': 'Backbone.js'},
                {'pattern': r'remix|@remix-run', 'name': 'Remix'},
                {'pattern': r'astro', 'name': 'Astro'},
                {'pattern': r'lit-element|lit-html|lit\.js', 'name': 'Lit'},
                {'pattern': r'alpine\.js|Alpine', 'name': 'Alpine.js'},
                {'pattern': r'stimulus', 'name': 'Stimulus'},
                {'pattern': r'htmx', 'name': 'HTMX'},
                {'pattern': r'bootstrap\b|bootstrap\.', 'name': 'Bootstrap'},
                {'pattern': r'tailwind|tailwindcss', 'name': 'Tailwind CSS'},
                {'pattern': r'foundation\.js|foundation\.css', 'name': 'Foundation'},
                {'pattern': r'bulma', 'name': 'Bulma'},
                {'pattern': r'materialize', 'name': 'Materialize'},
                {'pattern': r'chakra', 'name': 'Chakra UI'},
                {'pattern': r'mantine', 'name': 'Mantine UI'},
            ],
            'analytics': [
                {'pattern': r'google-analytics|GA_ID|gtag|ga\(|ga\.js|gtm\.js', 'name': 'Google Analytics'},
                {'pattern': r'googletagmanager|GTM-', 'name': 'Google Tag Manager'},
                {'pattern': r'hotjar|hotjar\.js', 'name': 'Hotjar'},
                {'pattern': r'mixpanel|mixpanel\.init', 'name': 'Mixpanel'},
                {'pattern': r'amplitude|amplitude\.init', 'name': 'Amplitude'},
                {'pattern': r'heap|heap\.load', 'name': 'Heap'},
                {'pattern': r'segment|analytics\.load', 'name': 'Segment'},
                {'pattern': r'facebook\.com/en_US/fbevents|fbq\(', 'name': 'Facebook Pixel'},
                {'pattern': r'pinterest\.com/pinit|pixel', 'name': 'Pinterest Tag'},
                {'pattern': r'twitter-ads|twq\(', 'name': 'Twitter Ads'},
                {'pattern': r'linkedin-insight|_linkedin', 'name': 'LinkedIn Insight'},
                {'pattern': r'fullstory|fullstory\.com', 'name': 'FullStory'},
                {'pattern': r'luckyorange|luckyorange\.com', 'name': 'LuckyOrange'},
                {'pattern': r'optimizely|optimizely\.com', 'name': 'Optimizely'},
                {'pattern': r'vwo|visual-website-optimizer', 'name': 'VWO'},
                {'pattern': r'crazyegg|crazyegg\.com', 'name': 'CrazyEgg'},
                {'pattern': r'mouseflow|mouseflow\.com', 'name': 'Mouseflow'},
                {'pattern': r'clarity|clarity\.microsoft', 'name': 'Microsoft Clarity'},
                {'pattern': r'sentry|sentry\.io', 'name': 'Sentry'},
                {'pattern': r'datadog|datadogrum', 'name': 'Datadog RUM'},
                {'pattern': r'newrelic|newrelic\.com', 'name': 'New Relic'},
            ],
            'cdns': [
                {'pattern': r'cloudflare|cf-ray|cdn\.cloudflare', 'name': 'Cloudflare'},
                {'pattern': r'cdn\.jsdelivr|jsdelivr', 'name': 'jsDelivr'},
                {'pattern': r'unpkg\.com', 'name': 'unpkg'},
                {'pattern': r'cdnjs\.cloudflare|cdnjs\.com', 'name': 'cdnjs'},
                {'pattern': r'cloudfront\.net', 'name': 'AWS CloudFront'},
                {'pattern': r'akamai|akamaihd', 'name': 'Akamai'},
                {'pattern': r'fastly', 'name': 'Fastly'},
                {'pattern': r'stackpath|stackpathcdn', 'name': 'StackPath'},
                {'pattern': r'keycdn', 'name': 'KeyCDN'},
                {'pattern': r'bunnycdn|bunny\.net', 'name': 'Bunny CDN'},
                {'pattern': r'googleapis\.com|google\.com/.*/fonts', 'name': 'Google CDN'},
                {'pattern': r'azureedge\.net', 'name': 'Azure CDN'},
                {'pattern': r'netlify|netlify\.app', 'name': 'Netlify CDN'},
                {'pattern': r'vercel\.com|vercel\.app', 'name': 'Vercel Edge'},
            ],
        }

    def _detect_cms(self, soup: BeautifulSoup, html: str) -> List[str]:
        detected = []
        html_lower = html.lower()

        if 'wp-content' in html or 'wp-includes' in html or 'wp-json' in html:
            detected.append('WordPress')
        if soup.find('meta', {'name': 'generator', 'content': re.compile(r'wordpress', re.I)}):
            detected.append('WordPress')
        if 'joomla' in html_lower or 'com_content' in html or 'option=com_' in html:
            detected.append('Joomla')
        if 'drupal' in html_lower or 'drupal.js' in html:
            detected.append('Drupal')
        if 'magento' in html_lower or 'mage' in html_lower:
            detected.append('Magento')
        if 'shopify' in html_lower or 'cdn.shopify' in html:
            detected.append('Shopify')
        if 'wix.com' in html_lower or 'wixstatic' in html:
            detected.append('Wix')
        if 'squarespace' in html_lower:
            detected.append('Squarespace')
        if 'ghost' in html_lower:
            detected.append('Ghost')
        return list(set(detected))

    def _detect_frameworks(self, soup: BeautifulSoup, html: str) -> List[str]:
        detected = []
        html_lower = html.lower()

        if 'react' in html_lower or 'ReactDOM' in html:
            detected.append('React')
        if 'vue' in html_lower or '__VUE__' in html:
            detected.append('Vue.js')
        if 'angular' in html_lower or 'ng-app' in html or 'ng-controller' in html:
            detected.append('Angular')
        if 'next' in html_lower or '__NEXT_DATA__' in html:
            detected.append('Next.js')
        if 'gatsby' in html_lower:
            detected.append('Gatsby')
        if 'bootstrap' in html_lower or re.search(r'bootstrap[\./]', html, re.I):
            detected.append('Bootstrap')
        if 'tailwind' in html_lower or 'tailwindcss' in html:
            detected.append('Tailwind CSS')
        if 'alpine' in html_lower:
            detected.append('Alpine.js')
        if 'htmx' in html_lower:
            detected.append('HTMX')
        return list(set(detected))

    def _detect_js_libraries(self, soup: BeautifulSoup, html: str) -> List[str]:
        detected = []
        html_lower = html.lower()

        if 'jquery' in html_lower:
            detected.append('jQuery')
        if 'd3' in html_lower:
            detected.append('D3.js')
        if 'chart' in html_lower:
            detected.append('Chart.js')
        if 'three' in html_lower:
            detected.append('Three.js')
        if 'lodash' in html_lower:
            detected.append('Lodash')
        if 'moment' in html_lower:
            detected.append('Moment.js')
        if 'axios' in html_lower:
            detected.append('Axios')
        if 'swiper' in html_lower:
            detected.append('Swiper')
        if 'gsap' in html_lower or 'greensock' in html_lower:
            detected.append('GSAP')
        if 'framer' in html_lower:
            detected.append('Framer Motion')
        if 'swr' in html_lower:
            detected.append('SWR')
        if 'react-query' in html_lower:
            detected.append('React Query')
        return list(set(detected))

    def _detect_analytics(self, soup: BeautifulSoup, html: str) -> List[str]:
        detected = []
        html_lower = html.lower()

        if 'google-analytics' in html or 'GA_ID' in html or 'gtag' in html or 'ga(' in html:
            detected.append('Google Analytics')
        if 'googletagmanager' in html or 'GTM-' in html:
            detected.append('Google Tag Manager')
        if 'hotjar' in html_lower:
            detected.append('Hotjar')
        if 'mixpanel' in html_lower:
            detected.append('Mixpanel')
        if 'amplitude' in html_lower:
            detected.append('Amplitude')
        if 'heap' in html_lower:
            detected.append('Heap')
        if 'segment' in html_lower or 'analytics.load' in html:
            detected.append('Segment')
        if 'fbevents' in html or 'fbq(' in html:
            detected.append('Facebook Pixel')
        if 'clarity' in html_lower:
            detected.append('Microsoft Clarity')
        if 'fullstory' in html_lower:
            detected.append('FullStory')
        if 'sentry' in html_lower:
            detected.append('Sentry')
        return list(set(detected))

    def _detect_cdns(self, soup: BeautifulSoup, html: str) -> List[str]:
        detected = []

        if 'cloudflare' in html or 'cf-ray' in str(soup):
            detected.append('Cloudflare')
        if 'cdn.jsdelivr.net' in html:
            detected.append('jsDelivr')
        if 'unpkg.com' in html:
            detected.append('unpkg')
        if 'cdnjs.cloudflare.com' in html:
            detected.append('cdnjs')
        if 'cloudfront.net' in html:
            detected.append('AWS CloudFront')
        if 'akamai' in html:
            detected.append('Akamai')
        if 'fastly' in html:
            detected.append('Fastly')
        if 'googleapis.com' in html:
            detected.append('Google CDN')
        if 'azureedge.net' in html:
            detected.append('Azure CDN')
        return list(set(detected))

    def _detect_servers(self, headers: Dict[str, str], soup: BeautifulSoup) -> List[str]:
        detected = []

        server = headers.get('Server', '')
        if server:
            server_clean = server.split('/')[0].strip()
            detected.append(f'{server_clean}')

        via = headers.get('Via', '')
        if 'cloudflare' in via.lower():
            detected.append('Cloudflare Proxy')
        if 'nginx' in server.lower():
            detected.append('Nginx')
        elif 'apache' in server.lower():
            detected.append('Apache')
        elif 'cloudflare' in server.lower():
            detected.append('Cloudflare')
        elif 'openresty' in server.lower():
            detected.append('OpenResty')
        elif 'caddy' in server.lower():
            detected.append('Caddy')
        elif 'iis' in server.upper():
            detected.append('IIS')
        elif 'gunicorn' in server.lower():
            detected.append('Gunicorn')

        powered_by = headers.get('X-Powered-By', '')
        if powered_by:
            detected.append(powered_by.split('/')[0].strip())

        if not detected:
            detected.append('Detection requires HTTP header analysis')

        return list(set(detected))

    def _detect_hosting(self, headers: Dict[str, str], html: str, url: str) -> str:
        html_lower = html.lower()

        if 'vercel' in html_lower or 'vercel.app' in url:
            return 'Vercel'
        if 'netlify' in html_lower or '.netlify.app' in url:
            return 'Netlify'
        if 'heroku' in html_lower or '.herokuapp.com' in url:
            return 'Heroku'
        if 'cloudfront' in html:
            if 'amazonaws' in html or 's3' in html:
                return 'AWS (CloudFront + S3)'
            return 'AWS'
        if 'cloudflare' in html:
            return 'Cloudflare'

        try:
            domain = re.sub(r'^https?://', '', url).split('/')[0]
            ip = socket.gethostbyname(domain)
            return f'IP: {ip}'
        except Exception:
            return 'Unknown'

    def _detect_other_tools(self, soup: BeautifulSoup, html: str) -> List[str]:
        detected = []
        html_lower = html.lower()

        if 'stripe' in html_lower:
            detected.append('Stripe')
        if 'paypal' in html_lower:
            detected.append('PayPal')
        if 'intercom' in html_lower:
            detected.append('Intercom')
        if 'zendesk' in html_lower:
            detected.append('Zendesk')
        if 'mailchimp' in html_lower:
            detected.append('Mailchimp')
        if 'hubspot' in html_lower:
            detected.append('HubSpot')
        if 'salesforce' in html_lower:
            detected.append('Salesforce')
        if 'zapier' in html_lower:
            detected.append('Zapier')
        if 'crisp' in html_lower:
            detected.append('Crisp Chat')
        if 'tawk' in html_lower:
            detected.append('Tawk.to')
        if 'recaptcha' in html_lower or 'g-recaptcha' in html:
            detected.append('reCAPTCHA')
        if 'algolia' in html_lower:
            detected.append('Algolia')
        if 'elastic' in html_lower:
            detected.append('Elasticsearch')
        if 'mapbox' in html_lower:
            detected.append('Mapbox')
        if 'google-maps' in html_lower or 'maps.googleapis' in html:
            detected.append('Google Maps')
        if 'youtube' in html_lower or 'youtube.com' in html or 'youtu.be' in html:
            detected.append('YouTube Embed')
        if 'vimeo' in html_lower:
            detected.append('Vimeo Embed')
        if 'cookiebot' in html_lower:
            detected.append('Cookiebot')
        if 'onetrust' in html_lower:
            detected.append('OneTrust')
        if 'cookielaw' in html_lower:
            detected.append('Cookie Law Info')
        if 'font-awesome' in html_lower or 'fontawesome' in html_lower:
            detected.append('Font Awesome')
        if 'google-fonts' in html_lower or 'fonts.googleapis' in html:
            detected.append('Google Fonts')
        if 'typekit' in html_lower or 'use.typekit' in html:
            detected.append('Adobe Fonts')
        return list(set(detected))

    def _detect_all_tech(self, soup: BeautifulSoup, html: str) -> List[str]:
        all_tech = (
            self._detect_cms(soup, html) +
            self._detect_frameworks(soup, html) +
            self._detect_js_libraries(soup, html) +
            self._detect_analytics(soup, html) +
            self._detect_cdns(soup, html) +
            self._detect_other_tools(soup, html)
        )
        return list(set(all_tech))
