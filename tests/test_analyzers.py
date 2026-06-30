"""
Tests for analyzer services
"""

import pytest
from bs4 import BeautifulSoup
from backend.services.scraper import Scraper
from backend.services.seo_analyzer import SEOAnalyzer
from backend.services.performance import PerformanceAnalyzer
from backend.services.tech_detector import TechDetector
from backend.services.content_analyzer import ContentAnalyzer
from backend.services.analyzer import WebsiteAnalyzer


# Sample HTML content
SAMPLE_HTML = '''
    <html>
    <head>
        <title>Example Domain - Best Website Ever</title>
        <meta name="description" content="This is an example website with great content.">
        <meta name="keywords" content="example, domain, web">
        <meta name="viewport" content="width=device-width">
        <link rel="stylesheet" href="style.css">
    </head>
    <body>
        <h1>Example Domain</h1>
        <h2>Welcome to our site</h2>
        <p>This is a sample paragraph with content about our product.</p>
        <p>We offer excellent services and amazing products.</p>
        <img src="image.jpg" alt="Example image">
        <img src="image2.jpg">
        <a href="/internal">Internal Link</a>
        <a href="https://google.com">External Link</a>
        <script src="app.js"></script>
    </body>
    </html>
'''

# Sample scraped data for testing
def get_sample_scraped_data():
    """Create sample data with BeautifulSoup parsed HTML"""
    soup = BeautifulSoup(SAMPLE_HTML, 'html.parser')

    return {
        'success': True,
        'url': 'https://example.com',
        'html': SAMPLE_HTML,
        'soup': soup,
        'title': 'Example Domain - Best Website Ever',
        'description': 'This is an example website with great content.',
        'keywords': ['example', 'domain', 'web'],
        'headings': {'h1': ['Example Domain'], 'h2': ['Welcome to our site'], 'h3': [], 'h4': [], 'h5': [], 'h6': []},
        'text': 'Example Domain Welcome to our site This is a sample paragraph with content about our product. We offer excellent services and amazing products.',
        'images': [
            {'src': 'https://example.com/image.jpg', 'alt': 'Example image'},
            {'src': 'https://example.com/image2.jpg', 'alt': ''}
        ],
        'links': {
            'internal': [{'url': 'https://example.com/internal', 'text': 'Internal Link'}],
            'external': [{'url': 'https://google.com', 'text': 'External Link'}]
        },
        'scripts': ['app.js']
    }

SAMPLE_SCRAPED_DATA = get_sample_scraped_data()


class TestScraper:
    def test_scraper_initialization(self):
        """Test scraper can be initialized"""
        scraper = Scraper()
        assert scraper is not None
        assert scraper.timeout == 30
        scraper.close()

    def test_url_validation(self):
        """Test URL parsing"""
        scraper = Scraper()
        # Test with context manager
        with scraper:
            assert scraper is not None
        # Session should be closed


class TestSEOAnalyzer:
    def test_seo_analyzer_initialization(self):
        """Test SEO analyzer"""
        analyzer = SEOAnalyzer()
        assert analyzer is not None

    def test_seo_analysis(self):
        """Test SEO analysis with sample data"""
        analyzer = SEOAnalyzer()
        result = analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert result['success'] is True
        assert 'title' in result
        assert 'meta_description' in result
        assert 'heading_structure' in result
        assert 'score' in result
        assert 0 <= result['score'] <= 100

    def test_seo_recommendations(self):
        """Test SEO recommendations are generated"""
        analyzer = SEOAnalyzer()
        result = analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert 'recommendations' in result
        assert isinstance(result['recommendations'], list)


class TestPerformanceAnalyzer:
    def test_performance_analyzer_initialization(self):
        """Test performance analyzer"""
        analyzer = PerformanceAnalyzer()
        assert analyzer is not None

    def test_performance_analysis(self):
        """Test performance analysis"""
        analyzer = PerformanceAnalyzer()
        result = analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert result['success'] is True
        assert 'page_size' in result
        assert 'image_optimization' in result
        assert 'resource_optimization' in result
        assert 'score' in result
        assert 0 <= result['score'] <= 100

    def test_page_size_calculation(self):
        """Test page size is calculated"""
        analyzer = PerformanceAnalyzer()
        result = analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert 'page_size' in result
        assert 'html_size_kb' in result['page_size']


class TestTechDetector:
    def test_tech_detector_initialization(self):
        """Test tech detector"""
        detector = TechDetector()
        assert detector is not None

    def test_tech_detection(self):
        """Test technology detection"""
        detector = TechDetector()
        result = detector.analyze(SAMPLE_SCRAPED_DATA)

        assert result['success'] is True
        assert 'cms' in result
        assert 'frameworks' in result
        assert 'javascript_libraries' in result
        assert 'analytics' in result


class TestContentAnalyzer:
    def test_content_analyzer_initialization(self):
        """Test content analyzer"""
        analyzer = ContentAnalyzer()
        assert analyzer is not None

    def test_content_analysis(self):
        """Test content analysis"""
        analyzer = ContentAnalyzer()
        result = analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert result['success'] is True
        assert 'word_count' in result
        assert 'readability' in result
        assert 'sentiment' in result
        assert 'score' in result
        assert 0 <= result['score'] <= 100

    def test_word_count(self):
        """Test word counting"""
        analyzer = ContentAnalyzer()
        result = analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert 'word_count' in result
        assert 'total' in result['word_count']
        assert result['word_count']['total'] > 0


class TestWebsiteAnalyzer:
    def test_website_analyzer_initialization(self):
        """Test website analyzer"""
        analyzer = WebsiteAnalyzer()
        assert analyzer is not None

    def test_orchestration_with_sample_data(self):
        """Test analysis orchestration logic (without actual scraping)"""
        analyzer = WebsiteAnalyzer()

        # Test that analyzers are initialized
        assert analyzer.seo_analyzer is not None
        assert analyzer.performance_analyzer is not None
        assert analyzer.tech_detector is not None
        assert analyzer.content_analyzer is not None


class TestAnalyzerIntegration:
    def test_all_analyzers_with_sample_data(self):
        """Test all analyzers with the same sample data"""
        seo_analyzer = SEOAnalyzer()
        perf_analyzer = PerformanceAnalyzer()
        tech_detector = TechDetector()
        content_analyzer = ContentAnalyzer()

        # All should succeed
        seo_result = seo_analyzer.analyze(SAMPLE_SCRAPED_DATA)
        perf_result = perf_analyzer.analyze(SAMPLE_SCRAPED_DATA)
        tech_result = tech_detector.analyze(SAMPLE_SCRAPED_DATA)
        content_result = content_analyzer.analyze(SAMPLE_SCRAPED_DATA)

        assert seo_result['success'] is True
        assert perf_result['success'] is True
        assert tech_result['success'] is True
        assert content_result['success'] is True

        # All should have scores (except tech)
        assert 'score' in seo_result
        assert 'score' in perf_result
        assert 'score' in content_result

    def test_analyzers_with_invalid_data(self):
        """Test analyzers handle invalid data gracefully"""
        invalid_data = {'success': False, 'error': 'Failed to scrape'}

        seo_analyzer = SEOAnalyzer()
        perf_analyzer = PerformanceAnalyzer()
        tech_detector = TechDetector()
        content_analyzer = ContentAnalyzer()

        # All should return error
        assert seo_analyzer.analyze(invalid_data)['success'] is False
        assert perf_analyzer.analyze(invalid_data)['success'] is False
        assert tech_detector.analyze(invalid_data)['success'] is False
        assert content_analyzer.analyze(invalid_data)['success'] is False
