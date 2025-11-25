"""
Keyword Extraction Module
Uses TF-IDF to extract important keywords (lightweight implementation)
"""

from collections import Counter
import math
from nltk.tokenize import word_tokenize
import nltk


class KeywordExtractor:
    """Extract keywords using TF-IDF (lightweight implementation)"""
    
    def __init__(self, max_features=100, min_df=1, max_df=0.8):
        """
        Initialize keyword extractor
        
        Args:
            max_features: Maximum number of features to extract
            min_df: Minimum document frequency
            max_df: Maximum document frequency
        """
        self.max_features = max_features
        self.min_df = min_df
        self.max_df = max_df
        self.feature_names = None
        self.stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'or', 'that',
            'the', 'to', 'was', 'will', 'with', 'this', 'but', 'they', 'have',
            'had', 'what', 'when', 'where', 'who', 'which', 'why', 'how'
        }
    
    def _calculate_tfidf(self, text, words_list):
        """Calculate TF-IDF scores for words"""
        scores = {}
        doc_count = 1
        
        # Calculate term frequency (TF)
        tokens = word_tokenize(text.lower())
        total_terms = len(tokens)
        
        for word in words_list:
            tf = tokens.count(word) / total_terms if total_terms > 0 else 0
            # Simple IDF calculation (document frequency)
            idf = math.log(doc_count + 1)
            tfidf = tf * idf
            scores[word] = tfidf
        
        return scores
    
    def extract_keywords(self, text, top_n=20):
        """
        Extract top keywords from text using simple TF-IDF
        
        Args:
            text: Text to analyze
            top_n: Number of top keywords to return
            
        Returns:
            list: List of (keyword, score) tuples
        """
        # Tokenize and clean
        tokens = word_tokenize(text.lower())
        tokens = [t for t in tokens if t.isalpha() and t not in self.stop_words and len(t) > 2]
        
        # Count word frequencies
        word_freq = Counter(tokens)
        
        # Calculate simple TF-IDF scores
        scores = self._calculate_tfidf(text, list(word_freq.keys()))
        
        # Sort by score
        sorted_words = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_words[:top_n]
    
    def extract_keywords_by_sentence(self, sentences, top_n=30):
        """
        Extract keywords from multiple sentences
        
        Args:
            sentences: List of sentences
            top_n: Number of top keywords to return
            
        Returns:
            list: List of (keyword, score) tuples
        """
        # Join sentences for TF-IDF
        text = ' '.join(sentences)
        
        return self.extract_keywords(text, top_n=top_n)
    
    def get_sentence_keywords(self, sentences, top_keywords_per_sentence=5):
        """
        Get top keywords for each sentence
        
        Args:
            sentences: List of sentences
            top_keywords_per_sentence: Number of keywords per sentence
            
        Returns:
            list: List of dicts with sentence and its keywords
        """
        result = []
        
        for sentence in sentences:
            if len(sentence.split()) < 3:
                continue
            
            # Extract keywords for this sentence
            keywords = self.extract_keywords(sentence, top_n=top_keywords_per_sentence)
            
            result.append({
                'sentence': sentence,
                'keywords': keywords
            })
        
        return result
    
    def extract_important_terms(self, text, top_n=50, min_word_length=3):
        """
        Extract important single-word terms (for fill-in-the-blank questions)
        
        Args:
            text: Text to analyze
            top_n: Number of top terms to return
            min_word_length: Minimum length of words to consider
            
        Returns:
            list: List of (term, score) tuples
        """
        # Tokenize and clean
        tokens = word_tokenize(text.lower())
        tokens = [
            t for t in tokens 
            if t.isalpha() and len(t) >= min_word_length and t not in self.stop_words
        ]
        
        # Count frequencies
        word_freq = Counter(tokens)
        
        # Sort by frequency
        sorted_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_terms[:top_n]
