"""
FlowSync Sentiment Analyzer
Advanced sentiment analysis with rule-based fallback
"""

import re
from typing import Dict, List, Any
from datetime import datetime


class SentimentAnalyzer:
    """Rule-based sentiment analyzer with AI enhancement"""

    # Sentiment word lists
    URGENT_WORDS = [
        'urgent', 'asap', 'emergency', 'critical', 'broken', 'not working',
        'down', 'outage', 'crash', 'error', 'fail', 'immediately', 'rush'
    ]

    NEGATIVE_WORDS = [
        'angry', 'frustrated', 'disappointed', 'terrible', 'worst', 'hate',
        'useless', 'awful', 'horrible', 'bad', 'wrong', 'issue', 'problem',
        'complaint', 'unhappy', 'sad', 'annoyed', 'irritated'
    ]

    POSITIVE_WORDS = [
        'great', 'awesome', 'love', 'thank', 'happy', 'excellent', 'good',
        'perfect', 'amazing', 'wonderful', 'fantastic', 'helpful', 'satisfied',
        'pleased', 'glad', 'appreciate'
    ]

    ESCALATION_TRIGGERS = [
        'manager', 'supervisor', 'cancel', 'refund', 'lawsuit', 'legal',
        'complaint', 'unacceptable', 'demand', 'never again', 'worst experience'
    ]

    def __init__(self):
        self.compiled_patterns = {
            'urgent': re.compile(r'\b(' + '|'.join(self.URGENT_WORDS) + r')\b', re.IGNORECASE),
            'negative': re.compile(r'\b(' + '|'.join(self.NEGATIVE_WORDS) + r')\b', re.IGNORECASE),
            'positive': re.compile(r'\b(' + '|'.join(self.POSITIVE_WORDS) + r')\b', re.IGNORECASE),
            'escalation': re.compile(r'\b(' + '|'.join(self.ESCALATION_TRIGGERS) + r')\b', re.IGNORECASE)
        }

    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text

        Returns:
            dict: {
                'sentiment': str,
                'confidence': float,
                'urgency_level': int,
                'keywords': list,
                'requires_escalation': bool,
                'scores': dict
            }
        """
        # Find all matches
        urgent_matches = self.compiled_patterns['urgent'].findall(text)
        negative_matches = self.compiled_patterns['negative'].findall(text)
        positive_matches = self.compiled_patterns['positive'].findall(text)
        escalation_matches = self.compiled_patterns['escalation'].findall(text)

        # Calculate scores
        urgent_score = len(urgent_matches)
        negative_score = len(negative_matches)
        positive_score = len(positive_matches)
        escalation_score = len(escalation_matches)

        # Determine sentiment
        if escalation_score > 0 or urgent_score >= 2:
            sentiment = 'urgent'
        elif negative_score > positive_score:
            sentiment = 'negative'
        elif positive_score > negative_score:
            sentiment = 'positive'
        else:
            sentiment = 'neutral'

        # Calculate confidence
        total_matches = urgent_score + negative_score + positive_score
        if total_matches == 0:
            confidence = 0.5
        else:
            dominant_score = max(urgent_score, negative_score, positive_score)
            confidence = min(0.95, 0.6 + (dominant_score / total_matches) * 0.35)

        # Calculate urgency level (1-10)
        urgency_level = min(10, urgent_score * 2 + escalation_score * 3 + negative_score)

        # Extract keywords
        keywords = list(set([m.lower() for m in urgent_matches + negative_matches + positive_matches]))

        return {
            'sentiment': sentiment,
            'confidence': round(confidence, 2),
            'urgency_level': urgency_level,
            'keywords': keywords[:10],  # Limit to 10 keywords
            'requires_escalation': escalation_score > 0,
            'scores': {
                'urgent': urgent_score,
                'negative': negative_score,
                'positive': positive_score,
                'escalation': escalation_score
            },
            'analyzed_at': datetime.now().isoformat()
        }

    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Analyze sentiment for multiple texts"""
        return [self.analyze(text) for text in texts]

    def get_sentiment_trend(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze trend from multiple sentiment analyses"""
        if not analyses:
            return {'trend': 'stable', 'average_sentiment': 'neutral'}

        sentiment_counts = {
            'positive': 0,
            'neutral': 0,
            'negative': 0,
            'urgent': 0
        }

        total_urgency = 0

        for analysis in analyses:
            sentiment = analysis.get('sentiment', 'neutral')
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
            total_urgency += analysis.get('urgency_level', 0)

        # Determine dominant sentiment
        dominant_sentiment = max(sentiment_counts, key=sentiment_counts.get)
        total = len(analyses)

        return {
            'trend': dominant_sentiment,
            'distribution': sentiment_counts,
            'average_urgency': round(total_urgency / total, 2),
            'urgent_percentage': round((sentiment_counts['urgent'] / total) * 100, 2),
            'negative_percentage': round(((sentiment_counts['negative'] + sentiment_counts['urgent']) / total) * 100, 2)
        }


# Global instance
sentiment_analyzer = SentimentAnalyzer()


def analyze_sentiment(text: str) -> Dict[str, Any]:
    """Convenience function for sentiment analysis"""
    return sentiment_analyzer.analyze(text)
