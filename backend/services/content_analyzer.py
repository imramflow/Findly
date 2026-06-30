import logging
import re
from typing import Dict, Any, List
from collections import Counter

try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning('TextBlob not available — sentiment analysis will use basic keyword matching')

logger = logging.getLogger(__name__)


class ContentAnalyzer:
    def analyze(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        if not scraped_data.get('success'):
            return {'success': False, 'error': 'Invalid scraped data'}

        try:
            text = scraped_data.get('text', '')
            title = scraped_data.get('title', '')
            description = scraped_data.get('description', '')
            html = scraped_data.get('html', '')

            if not text:
                return {'success': False, 'error': 'No text content found'}

            return {
                'success': True,
                'word_count': self._count_words(text),
                'readability': self._analyze_readability(text),
                'uniqueness': self._estimate_uniqueness(text),
                'sentiment': self._analyze_sentiment(text),
                'topics': self._extract_topics(text),
                'ngrams': self._extract_ngrams(text),
                'content_structure': self._analyze_structure(title, description, text, scraped_data),
                'content_ratio': self._content_to_html_ratio(text, html),
                'score': self._calculate_content_score(text, title, description),
                'recommendations': self._generate_recommendations(text, title, html),
            }

        except Exception as e:
            logger.error(f'Content analysis error: {e}')
            return {'success': False, 'error': str(e)}

    def _count_words(self, text: str) -> Dict[str, Any]:
        words = text.split()
        word_count = len(words)
        char_count = len(text)
        avg_word_length = char_count / word_count if word_count > 0 else 0
        sentences = len(re.split(r'[.!?]+', text))

        return {
            'total': word_count,
            'characters': char_count,
            'average_word_length': round(avg_word_length, 2),
            'sentences': sentences,
            'words_per_sentence': round(word_count / sentences, 1) if sentences > 0 else 0,
        }

    def _analyze_readability(self, text: str) -> Dict[str, Any]:
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        words = text.split()

        if not sentences or not words:
            return {'grade_level': 0, 'readability': 'unknown'}

        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = sum(len(w) for w in words) / len(words) if words else 0

        avg_syllables_per_word = sum(self._count_syllables(w) for w in words) / len(words) if words else 0

        # Flesch Reading Ease
        flesch = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        flesch = max(0, min(100, flesch))

        # Flesch-Kincaid Grade Level
        grade = (0.39 * avg_sentence_length) + (11.8 * avg_syllables_per_word) - 15.59
        grade = max(0, min(18, grade))

        return {
            'grade_level': round(grade, 1),
            'flesch_reading_ease': round(flesch, 1),
            'readability': self._flesch_to_label(flesch),
            'average_sentence_length': round(avg_sentence_length, 1),
            'average_word_length': round(avg_word_length, 2),
            'recommendations': self._readability_recommendations(grade, flesch),
        }

    def _count_syllables(self, word: str) -> int:
        word = word.lower()
        if len(word) <= 3:
            return 1
        vowels = 'aeiouy'
        count = 0
        prev_is_vowel = False
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not prev_is_vowel:
                count += 1
            prev_is_vowel = is_vowel
        if word.endswith('e') and count > 1:
            count -= 1
        if count == 0:
            count = 1
        return count

    def _flesch_to_label(self, score: float) -> str:
        if score >= 90:
            return 'Very Easy'
        elif score >= 80:
            return 'Easy'
        elif score >= 70:
            return 'Fairly Easy'
        elif score >= 60:
            return 'Standard'
        elif score >= 50:
            return 'Fairly Difficult'
        elif score >= 30:
            return 'Difficult'
        else:
            return 'Very Difficult'

    def _estimate_uniqueness(self, text: str) -> Dict[str, Any]:
        words = text.lower().split()
        word_freq = Counter(words)
        unique_words = len(word_freq)
        total_words = len(words)
        uniqueness_score = (unique_words / total_words * 100) if total_words > 0 else 0

        repetition_issue = False
        most_common = word_freq.most_common(3)
        if most_common:
            for word, freq in most_common:
                if freq / total_words > 0.15:
                    repetition_issue = True

        return {
            'unique_word_ratio': f'{uniqueness_score:.1f}%',
            'unique_words': unique_words,
            'total_words': total_words,
            'estimated_uniqueness': 'High' if uniqueness_score > 80 else 'Medium' if uniqueness_score > 60 else 'Low',
            'has_repetition_issues': repetition_issue,
            'note': 'Estimate based on vocabulary diversity',
        }

    def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        if TEXTBLOB_AVAILABLE and len(text) > 20:
            try:
                blob = TextBlob(text[:5000])
                polarity = blob.sentiment.polarity
                subjectivity = blob.sentiment.subjectivity

                if polarity > 0.2:
                    sentiment = 'positive'
                elif polarity < -0.2:
                    sentiment = 'negative'
                else:
                    sentiment = 'neutral'

                return {
                    'sentiment': sentiment,
                    'polarity': round(polarity, 3),
                    'subjectivity': round(subjectivity, 3),
                    'confidence': 'High' if abs(polarity) > 0.5 else 'Medium' if abs(polarity) > 0.2 else 'Low',
                    'method': 'TextBlob (NLP)',
                }
            except Exception:
                pass

        positive_words = {
            'good', 'great', 'excellent', 'awesome', 'fantastic', 'amazing',
            'wonderful', 'love', 'best', 'perfect', 'powerful', 'innovative',
            'beautiful', 'outstanding', 'superior', 'remarkable', 'exceptional',
        }
        negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst', 'poor',
            'fail', 'failure', 'broken', 'issue', 'problem', 'error', 'ugly',
            'wrong', 'inferior', 'dreadful', 'mediocre', 'disappointing',
        }

        words = text.lower().split()
        pos_count = sum(1 for w in words if w in positive_words)
        neg_count = sum(1 for w in words if w in negative_words)

        if pos_count > neg_count:
            sentiment = 'positive'
            polarity = min(1.0, pos_count / max(1, len(words)) * 100)
        elif neg_count > pos_count:
            sentiment = 'negative'
            polarity = -min(1.0, neg_count / max(1, len(words)) * 100)
        else:
            sentiment = 'neutral'
            polarity = 0

        return {
            'sentiment': sentiment,
            'polarity': round(polarity, 3),
            'positive_words': pos_count,
            'negative_words': neg_count,
            'confidence': 'Low',
            'method': 'Keyword matching',
        }

    def _extract_topics(self, text: str) -> List[str]:
        words = text.lower().split()
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'is', 'are', 'be', 'been', 'being', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
            'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i',
            'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who',
            'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both',
            'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
            'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just',
            'also', 'its', 'has', 'had', 'was', 'were', 'been', 'being',
        }
        words = [w for w in words if len(w) > 3 and w not in stop_words]
        word_freq = Counter(words)
        return [word for word, _ in word_freq.most_common(7)]

    def _extract_ngrams(self, text: str) -> Dict[str, List[str]]:
        words = text.lower().split()
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'is', 'are', 'be', 'been', 'being', 'have', 'has', 'had',
        }
        words = [w for w in words if w not in stop_words and len(w) > 2]

        bigrams = [' '.join(words[i:i+2]) for i in range(len(words)-1)]
        trigrams = [' '.join(words[i:i+3]) for i in range(len(words)-2)]

        bigram_freq = Counter(bigrams).most_common(5)
        trigram_freq = Counter(trigrams).most_common(5)

        return {
            'bigrams': [bg for bg, _ in bigram_freq],
            'trigrams': [tg for tg, _ in trigram_freq],
        }

    def _content_to_html_ratio(self, text: str, html: str) -> Dict[str, Any]:
        text_len = len(text)
        html_len = len(html)
        ratio = (text_len / html_len * 100) if html_len > 0 else 0

        return {
            'text_characters': text_len,
            'html_characters': html_len,
            'ratio_percent': round(ratio, 2),
            'assessment': 'Good' if ratio > 40 else 'Average' if ratio > 20 else 'Low',
        }

    def _analyze_structure(self, title, description, text, scraped_data) -> Dict[str, Any]:
        headings = scraped_data.get('headings', {})
        links = scraped_data.get('links', {})
        images = scraped_data.get('images', [])

        structure_issues = []
        if not title:
            structure_issues.append('Missing page title')
        if not description:
            structure_issues.append('Missing meta description')
        if not headings.get('h1'):
            structure_issues.append('No H1 headings')
        if not text:
            structure_issues.append('Missing main content')
        if len(text) < 100:
            structure_issues.append('Very thin content (<100 characters)')

        return {
            'has_title': bool(title),
            'has_description': bool(description),
            'has_headings': bool(headings.get('h1') or headings.get('h2')),
            'has_images': len(images) > 0,
            'has_links': len(links.get('internal', [])) > 0,
            'total_headings': sum(len(v) for v in headings.values()),
            'total_images': len(images),
            'internal_links': len(links.get('internal', [])),
            'external_links': len(links.get('external', [])),
            'issues': structure_issues,
        }

    def _calculate_content_score(self, text: str, title: str, description: str) -> float:
        score = 30

        word_count = len(text.split())
        if word_count >= 2000:
            score += 20
        elif word_count >= 1000:
            score += 15
        elif word_count >= 500:
            score += 10
        elif word_count >= 300:
            score += 5

        if title:
            score += 10
            if len(title) >= 30:
                score += 5

        if description:
            score += 10
            if len(description) >= 120:
                score += 5

        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if len(sentences) > 20:
            score += 10
        elif len(sentences) > 10:
            score += 7
        elif len(sentences) > 5:
            score += 4

        words = text.split()
        unique_ratio = len(set(w.lower() for w in words)) / len(words) if words else 0
        score += int(unique_ratio * 10)

        return min(100, max(0, score))

    def _readability_recommendations(self, grade: float, flesch: float) -> List[str]:
        recs = []
        if grade > 12:
            recs.append(f'Content is complex (grade {grade}) — simplify sentences and vocabulary')
        if grade < 6 and flesch > 80:
            recs.append('Content is very basic — consider adding more depth and detail')
        if 8 <= grade <= 12:
            recs.append('Readability is well-targeted for most audiences')
        if flesch < 50:
            recs.append(f'Low readability score ({flesch}) — shorter sentences and simpler words help')
        return recs

    def _generate_recommendations(self, text: str, title: str, html: str) -> List[Dict[str, str]]:
        recommendations = []

        word_count = len(text.split())
        if word_count < 300:
            recommendations.append({
                'priority': 'high', 'category': 'content',
                'recommendation': f'Expand content to at least 300 words (currently {word_count})',
                'impact': 'More content improves SEO, engagement, and authority signals',
            })
        elif word_count < 1000:
            recommendations.append({
                'priority': 'medium', 'category': 'content',
                'recommendation': 'Consider expanding to 1000+ words for better rankings',
                'impact': 'Comprehensive content (1000+ words) ranks higher on average',
            })

        if not title or len(title) < 30:
            recommendations.append({
                'priority': 'high', 'category': 'title',
                'recommendation': 'Create a longer, more descriptive title (30-60 chars)',
                'impact': 'Descriptive titles improve CTR and search ranking',
            })

        words = text.split()
        if len(words) > 100:
            unique_ratio = len(set(w.lower() for w in words)) / len(words)
            if unique_ratio < 0.55:
                recommendations.append({
                    'priority': 'high', 'category': 'uniqueness',
                    'recommendation': 'Increase content uniqueness and reduce word repetition',
                    'impact': 'Original content ranks better and avoids duplicate content penalties',
                })

        text_len = len(text)
        html_len = len(html)
        if html_len > 0 and (text_len / html_len) < 0.15:
            recommendations.append({
                'priority': 'medium', 'category': 'structure',
                'recommendation': 'Low content-to-HTML ratio — reduce unnecessary code or add more text',
                'impact': 'Higher content ratio improves SEO signal strength',
            })

        if word_count > 50:
            sentences = re.split(r'[.!?]+', text)
            avg_sentence_length = word_count / len(sentences) if sentences else 0
            if avg_sentence_length > 25:
                recommendations.append({
                    'priority': 'medium', 'category': 'readability',
                    'recommendation': f'Average sentence length is {avg_sentence_length:.0f} words — aim for 15-20',
                    'impact': 'Shorter sentences improve readability and comprehension',
                })

        return recommendations[:5]
