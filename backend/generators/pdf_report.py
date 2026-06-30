"""
PDF Report Generator
Generates professional PDF reports from analysis results
"""

import logging
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.pdfgen import canvas

logger = logging.getLogger(__name__)


class PDFReportGenerator:
    """Generate PDF reports from analysis results"""

    def __init__(self):
        self.pagesize = letter
        self.styles = getSampleStyleSheet()
        self._add_custom_styles()

    def _add_custom_styles(self):
        """Add custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='Heading1Custom',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1e40af'),
            spaceAfter=30,
            fontName='Helvetica-Bold'
        ))

        self.styles.add(ParagraphStyle(
            name='Heading2Custom',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        ))

        self.styles.add(ParagraphStyle(
            name='BodyCustom',
            parent=self.styles['BodyText'],
            fontSize=10,
            leading=14,
            alignment=4
        ))

    def generate(self, analysis_result):
        """
        Generate PDF report from analysis results

        Args:
            analysis_result: Dictionary containing analysis results

        Returns:
            BytesIO object containing PDF data
        """
        try:
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=self.pagesize,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=0.75*inch,
                bottomMargin=0.75*inch,
            )

            # Build story (content)
            story = []
            story.extend(self._add_header(analysis_result))
            story.extend(self._add_scores(analysis_result))
            story.append(PageBreak())
            story.extend(self._add_seo_section(analysis_result))
            story.extend(self._add_performance_section(analysis_result))
            story.append(PageBreak())
            story.extend(self._add_technology_section(analysis_result))
            story.extend(self._add_content_section(analysis_result))
            story.extend(self._add_footer())

            # Build PDF
            doc.build(story)
            buffer.seek(0)
            return buffer

        except Exception as e:
            logger.error(f'PDF generation error: {e}')
            raise

    def _add_header(self, analysis_result):
        """Add header section"""
        elements = []

        # Title
        elements.append(Paragraph(
            'Findly Competitor Analysis Report',
            self.styles['Heading1Custom']
        ))

        # URL and date
        url = analysis_result.get('url', 'N/A')
        analyzed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        url_text = f'<b>Website:</b> {url}'
        elements.append(Paragraph(url_text, self.styles['Normal']))

        date_text = f'<b>Report Generated:</b> {analyzed_at}'
        elements.append(Paragraph(date_text, self.styles['Normal']))

        elements.append(Spacer(1, 0.2*inch))

        return elements

    def _add_scores(self, analysis_result):
        """Add overall scores section"""
        elements = []

        elements.append(Paragraph('Overall Scores', self.styles['Heading2Custom']))

        # Create scores table
        seo_score = int(analysis_result.get('seo', {}).get('score', 0))
        perf_score = int(analysis_result.get('performance', {}).get('score', 0))
        content_score = int(analysis_result.get('content', {}).get('score', 0))

        scores_data = [
            ['Metric', 'Score', 'Rating'],
            ['SEO Analysis', f'{seo_score}%', self._get_rating(seo_score)],
            ['Performance', f'{perf_score}%', self._get_rating(perf_score)],
            ['Content Quality', f'{content_score}%', self._get_rating(content_score)],
        ]

        scores_table = Table(scores_data, colWidths=[2*inch, 1.5*inch, 2*inch])
        scores_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
        ]))

        elements.append(scores_table)
        elements.append(Spacer(1, 0.3*inch))

        return elements

    def _add_seo_section(self, analysis_result):
        """Add SEO section"""
        elements = []

        seo = analysis_result.get('seo', {})
        if not seo or not seo.get('success'):
            return elements

        elements.append(Paragraph('SEO Analysis', self.styles['Heading2Custom']))

        # Title
        title = seo.get('title', {}).get('content', 'N/A')
        elements.append(Paragraph(f'<b>Page Title:</b> {title}', self.styles['Normal']))

        # Description
        desc = seo.get('meta_description', {}).get('content', 'N/A')
        elements.append(Paragraph(f'<b>Meta Description:</b> {desc}', self.styles['Normal']))

        # Headings
        heading_struct = seo.get('heading_structure', {})
        h1_count = heading_struct.get('h1_count', 0)
        h2_count = heading_struct.get('h2_count', 0)
        elements.append(Paragraph(
            f'<b>Headings:</b> {h1_count} H1, {h2_count} H2',
            self.styles['Normal']
        ))

        # Keywords
        keywords = seo.get('keywords', [])
        if keywords:
            keywords_text = ', '.join([f"{kw['keyword']} ({kw['density']})" for kw in keywords[:5]])
            elements.append(Paragraph(f'<b>Top Keywords:</b> {keywords_text}', self.styles['Normal']))

        # Recommendations
        recommendations = seo.get('recommendations', [])
        if recommendations:
            elements.append(Paragraph('Recommendations:', self.styles['Normal']))
            for rec in recommendations[:3]:
                rec_text = f"• {rec['title']}: {rec['description']}"
                elements.append(Paragraph(rec_text, self.styles['Normal']))

        elements.append(Spacer(1, 0.2*inch))

        return elements

    def _add_performance_section(self, analysis_result):
        """Add performance section"""
        elements = []

        perf = analysis_result.get('performance', {})
        if not perf or not perf.get('success'):
            return elements

        elements.append(Paragraph('Performance Metrics', self.styles['Heading2Custom']))

        # Page size
        page_size = perf.get('page_size', {})
        html_kb = page_size.get('html_size_kb', 0)
        elements.append(Paragraph(f'<b>Page Size:</b> {html_kb}KB', self.styles['Normal']))

        # Images
        img_opt = perf.get('image_optimization', {})
        total_img = img_opt.get('total', 0)
        alt_coverage = img_opt.get('alt_coverage', '0%')
        elements.append(Paragraph(
            f'<b>Images:</b> {total_img} images, {alt_coverage} alt text coverage',
            self.styles['Normal']
        ))

        # Core Web Vitals
        cwv = perf.get('core_web_vitals_estimate', {})
        if cwv:
            lcp = cwv.get('lcp', {}).get('estimate_ms', 0)
            elements.append(Paragraph(f'<b>LCP (est):</b> {lcp}ms', self.styles['Normal']))

        elements.append(Spacer(1, 0.2*inch))

        return elements

    def _add_technology_section(self, analysis_result):
        """Add technology section"""
        elements = []

        tech = analysis_result.get('technology', {})
        if not tech or not tech.get('success'):
            return elements

        elements.append(Paragraph('Technology Stack', self.styles['Heading2Custom']))

        # CMS
        cms = tech.get('cms', [])
        if cms:
            cms_text = ', '.join(cms)
            elements.append(Paragraph(f'<b>CMS:</b> {cms_text}', self.styles['Normal']))

        # Frameworks
        frameworks = tech.get('frameworks', [])
        if frameworks:
            fw_text = ', '.join(frameworks)
            elements.append(Paragraph(f'<b>Frameworks:</b> {fw_text}', self.styles['Normal']))

        # Analytics
        analytics = tech.get('analytics', [])
        if analytics:
            ana_text = ', '.join(analytics)
            elements.append(Paragraph(f'<b>Analytics:</b> {ana_text}', self.styles['Normal']))

        # CDNs
        cdns = tech.get('cdns', [])
        if cdns:
            cdn_text = ', '.join(cdns)
            elements.append(Paragraph(f'<b>CDNs:</b> {cdn_text}', self.styles['Normal']))

        elements.append(Spacer(1, 0.2*inch))

        return elements

    def _add_content_section(self, analysis_result):
        """Add content section"""
        elements = []

        content = analysis_result.get('content', {})
        if not content or not content.get('success'):
            return elements

        elements.append(Paragraph('Content Analysis', self.styles['Heading2Custom']))

        # Word count
        word_count = content.get('word_count', {}).get('total', 0)
        elements.append(Paragraph(f'<b>Word Count:</b> {word_count} words', self.styles['Normal']))

        # Readability
        readability = content.get('readability', {})
        grade = readability.get('grade_level', 'N/A')
        rb = readability.get('readability', 'N/A')
        elements.append(Paragraph(
            f'<b>Readability:</b> {rb} (Grade {grade})',
            self.styles['Normal']
        ))

        # Sentiment
        sentiment = content.get('sentiment', {}).get('sentiment', 'N/A')
        elements.append(Paragraph(f'<b>Sentiment:</b> {sentiment}', self.styles['Normal']))

        # Topics
        topics = content.get('topics', [])
        if topics:
            topics_text = ', '.join(topics)
            elements.append(Paragraph(f'<b>Main Topics:</b> {topics_text}', self.styles['Normal']))

        elements.append(Spacer(1, 0.2*inch))

        return elements

    def _add_footer(self):
        """Add footer section"""
        elements = []

        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph(
            '<b>Findly</b> - AI-Powered Competitor Analysis Platform',
            self.styles['Normal']
        ))
        elements.append(Paragraph(
            'For more information, visit findly.app',
            self.styles['Normal']
        ))

        return elements

    def _get_rating(self, score):
        """Get rating label based on score"""
        if score >= 90:
            return 'Excellent'
        elif score >= 70:
            return 'Good'
        elif score >= 50:
            return 'Fair'
        else:
            return 'Needs Improvement'
