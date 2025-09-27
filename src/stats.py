#!/usr/bin/env python3
"""
Statistics Calculator - Generate statistics and analytics for translation data
"""
import statistics
from collections import Counter, defaultdict
from typing import List, Dict, Any

class StatsCalculator:
    """Calculate various statistics for translation memory data"""
    
    def __init__(self):
        pass
    
    def calculate_basic_stats(self, segments: List[Dict]) -> Dict[str, Any]:
        """
        Calculate basic statistics for translation segments
        
        Args:
            segments: List of translation segments
            
        Returns:
            Dictionary with calculated statistics
        """
        if not segments:
            return {'error': 'No segments provided'}
        
        # Extract length data
        en_word_counts = [seg['en_words'] for seg in segments]
        it_word_counts = [seg['it_words'] for seg in segments]
        en_char_counts = [seg.get('char_count_en', len(seg['en'])) for seg in segments]
        it_char_counts = [seg.get('char_count_it', len(seg['it'])) for seg in segments]
        
        # Calculate basic statistics
        stats = {
            'total_segments': len(segments),
            'word_stats': {
                'english': {
                    'total_words': sum(en_word_counts),
                    'avg_words': round(statistics.mean(en_word_counts), 2),
                    'median_words': statistics.median(en_word_counts),
                    'min_words': min(en_word_counts),
                    'max_words': max(en_word_counts)
                },
                'italian': {
                    'total_words': sum(it_word_counts),
                    'avg_words': round(statistics.mean(it_word_counts), 2),
                    'median_words': statistics.median(it_word_counts),
                    'min_words': min(it_word_counts),
                    'max_words': max(it_word_counts)
                }
            },
            'character_stats': {
                'english': {
                    'total_chars': sum(en_char_counts),
                    'avg_chars': round(statistics.mean(en_char_counts), 2)
                },
                'italian': {
                    'total_chars': sum(it_char_counts),
                    'avg_chars': round(statistics.mean(it_char_counts), 2)
                }
            }
        }
        
        # Length distribution
        stats['length_distribution'] = self._calculate_length_distribution(en_word_counts)
        
        # Translation expansion ratio
        stats['expansion_ratio'] = round(
            stats['word_stats']['italian']['total_words'] / 
            stats['word_stats']['english']['total_words'], 3
        )
        
        # Quality indicators
        stats['quality_indicators'] = self._calculate_quality_indicators(segments)
        
        return stats
    
    def _calculate_length_distribution(self, word_counts: List[int]) -> Dict[str, Dict]:
        """Calculate distribution of segment lengths"""
        distribution = {
            'very_short': 0,    # 1-3 words
            'short': 0,         # 4-10 words
            'medium': 0,        # 11-25 words
            'long': 0,          # 26-50 words
            'very_long': 0      # 50+ words
        }
        
        for count in word_counts:
            if count <= 3:
                distribution['very_short'] += 1
            elif count <= 10:
                distribution['short'] += 1
            elif count <= 25:
                distribution['medium'] += 1
            elif count <= 50:
                distribution['long'] += 1
            else:
                distribution['very_long'] += 1
        
        total = len(word_counts)
        
        # Add percentages
        for category in distribution:
            percentage = round((distribution[category] / total) * 100, 1)
            distribution[category] = {
                'count': distribution[category],
                'percentage': percentage
            }
        
        return distribution
    
    def _calculate_quality_indicators(self, segments: List[Dict]) -> Dict[str, Any]:
        """Calculate quality indicators for the translation data"""
        
        identical_count = 0
        empty_count = 0
        very_short_count = 0
        very_long_count = 0
        
        for seg in segments:
            # Identical translations (might indicate issues)
            if seg['en'].strip() == seg['it'].strip():
                identical_count += 1
            
            # Empty or very short segments
            if len(seg['en'].strip()) == 0 or len(seg['it'].strip()) == 0:
                empty_count += 1
            elif seg['en_words'] <= 1 or seg['it_words'] <= 1:
                very_short_count += 1
            
            # Very long segments (might be problematic)
            if seg['en_words'] > 100 or seg['it_words'] > 100:
                very_long_count += 1
        
        total = len(segments)
        
        return {
            'identical_translations': {
                'count': identical_count,
                'percentage': round((identical_count / total) * 100, 2)
            },
            'empty_segments': {
                'count': empty_count,
                'percentage': round((empty_count / total) * 100, 2)
            },
            'very_short_segments': {
                'count': very_short_count,
                'percentage': round((very_short_count / total) * 100, 2)
            },
            'very_long_segments': {
                'count': very_long_count,
                'percentage': round((very_long_count / total) * 100, 2)
            }
        }
    
    def get_most_common_words(self, segments: List[Dict], lang: str = 'en', limit: int = 20) -> List[tuple]:
        """
        Get most common words in the specified language
        
        Args:
            segments: List of translation segments
            lang: Language ('en' or 'it')
            limit: Number of top words to return
            
        Returns:
            List of (word, count) tuples
        """
        all_words = []
        
        for seg in segments:
            text = seg.get(lang, '').lower()
            # Simple word extraction (can be improved with proper tokenization)
            words = [word.strip('.,!?;:"()[]{}') for word in text.split()]
            all_words.extend([word for word in words if len(word) > 2])
        
        word_counter = Counter(all_words)
        return word_counter.most_common(limit)
    
    def analyze_translation_patterns(self, segments: List[Dict]) -> Dict[str, Any]:
        """
        Analyze patterns in translations
        
        Args:
            segments: List of translation segments
            
        Returns:
            Dictionary with pattern analysis
        """
        patterns = {
            'length_correlation': 0.0,
            'common_structures': {},
            'punctuation_patterns': {}
        }
        
        # Length correlation between EN and IT
        en_lengths = [seg['en_words'] for seg in segments]
        it_lengths = [seg['it_words'] for seg in segments]
        
        if len(en_lengths) > 1:
            # Simple correlation calculation
            mean_en = statistics.mean(en_lengths)
            mean_it = statistics.mean(it_lengths)
            
            numerator = sum((en - mean_en) * (it - mean_it) 
                          for en, it in zip(en_lengths, it_lengths))
            
            en_var = sum((en - mean_en) ** 2 for en in en_lengths)
            it_var = sum((it - mean_it) ** 2 for it in it_lengths)
            
            if en_var > 0 and it_var > 0:
                patterns['length_correlation'] = round(
                    numerator / (en_var * it_var) ** 0.5, 3
                )
        
        return patterns