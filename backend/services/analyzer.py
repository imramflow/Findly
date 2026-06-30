import logging
from typing import Dict, Any
from backend.services.scraper import Scraper
from backend.services.seo_analyzer import SEOAnalyzer
from backend.services.performance import PerformanceAnalyzer
from backend.services.tech_detector import TechDetector
from backend.services.content_analyzer import ContentAnalyzer

logger = logging.getLogger(__name__)


class WebsiteAnalyzer:
    """Orchestrate complete website analysis"""

    def __init__(self):
        self.scraper = Scraper()
        self.seo_analyzer = SEOAnalyzer()
        self.performance_analyzer = PerformanceAnalyzer()
        self.tech_detector = TechDetector()
        self.content_analyzer = ContentAnalyzer()

    def analyze_complete(self, url: str) -> Dict[str, Any]:
        logger.info(f'Starting complete analysis for {url}')

        scraped_data = self.scraper.scrape(url)
        if not scraped_data.get('success'):
            logger.error(f'Scraping failed: {scraped_data.get("error")}')
            return {
                'success': False,
                'error': f'Failed to scrape website: {scraped_data.get("error")}',
                'url': url,
            }

        try:
            logger.debug('Running SEO analysis')
            seo_results = self.seo_analyzer.analyze(scraped_data)

            logger.debug('Running performance analysis')
            performance_results = self.performance_analyzer.analyze(scraped_data)

            logger.debug('Detecting technologies')
            tech_results = self.tech_detector.analyze(scraped_data)

            logger.debug('Running content analysis')
            content_results = self.content_analyzer.analyze(scraped_data)

            analysis_result = {
                'success': True,
                'url': url,
                'seo': seo_results,
                'performance': performance_results,
                'technology': tech_results,
                'content': content_results,
                'overall_score': self._calculate_overall_score(
                    seo_results, performance_results, tech_results, content_results
                ),
            }

            logger.info(f'Analysis completed successfully for {url}')
            return analysis_result

        except Exception as e:
            logger.error(f'Analysis error: {e}', exc_info=True)
            return {
                'success': False,
                'error': f'Analysis failed: {str(e)}',
                'url': url,
            }

    def _calculate_overall_score(
        self,
        seo_results: Dict,
        performance_results: Dict,
        tech_results: Dict,
        content_results: Dict,
    ) -> float:
        scores = []

        if seo_results.get('success') and 'score' in seo_results:
            scores.append(seo_results['score'] * 0.35)

        if performance_results.get('success') and 'score' in performance_results:
            scores.append(performance_results['score'] * 0.25)

        if content_results.get('success') and 'score' in content_results:
            scores.append(content_results['score'] * 0.25)

        if tech_results.get('success') and 'score' in tech_results:
            scores.append(tech_results['score'] * 0.15)

        if not scores:
            return 0

        weighted_sum = sum(scores)
        weight_total = sum([
            0.35 if seo_results.get('success') and 'score' in seo_results else 0,
            0.25 if performance_results.get('success') and 'score' in performance_results else 0,
            0.25 if content_results.get('success') and 'score' in content_results else 0,
            0.15 if tech_results.get('success') and 'score' in tech_results else 0,
        ])

        return min(100, max(0, weighted_sum / weight_total)) if weight_total > 0 else 0

    def close(self):
        self.scraper.close()
