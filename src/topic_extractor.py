"""
Topic and Key Sentence Extraction Module
Uses BM25 algorithm (lightweight TF-IDF alternative)
"""

from rank_bm25 import BM25Okapi
from collections import Counter
import math
from nltk.tokenize import word_tokenize
import nltk


class TopicExtractor:
    """Extract key topics and sentences using BM25 and TF-IDF"""
    
    def __init__(self):
        self.bm25 = None
        self.tokenized_corpus = None
    
    def _get_query_tokens(self, query):
        """Tokenize query for BM25"""
        tokens = word_tokenize(query.lower())
        return [t for t in tokens if t.isalnum()]
    
    def extract_key_sentences_bm25(self, sentences, top_n=10, keywords=None):
        """
        Extract key sentences using BM25 algorithm
        
        Args:
            sentences: List of sentences
            top_n: Number of top sentences to return
            keywords: Optional list of keywords to use as queries
            
        Returns:
            list: List of (sentence, score) tuples
        """
        if not sentences or len(sentences) == 0:
            return []
        
        # Tokenize corpus
        tokenized_corpus = [self._get_query_tokens(sent) for sent in sentences]
        
        # Create BM25 model
        bm25 = BM25Okapi(tokenized_corpus)
        
        # If no keywords provided, use sentences themselves
        if not keywords:
            # Find sentences with highest overall importance
            scores = []
            for i, sent in enumerate(sentences):
                tokens = self._get_query_tokens(sent)
                score = sum(bm25.get_scores(tokens))
                scores.append((i, score))
        else:
            # Score sentences against keywords
            scores = []
            for i, sent in enumerate(sentences):
                sent_tokens = self._get_query_tokens(sent)
                sent_score = 0
                
                for keyword in keywords:
                    keyword_tokens = self._get_query_tokens(keyword)
                    sent_score += sum(bm25.get_scores([keyword_tokens[0]]))
                
                scores.append((i, sent_score))
        
        # Sort by score and get top sentences
        sorted_indices = sorted(scores, key=lambda x: x[1], reverse=True)[:top_n]
        
        # Maintain original order
        result = [(sentences[idx], score) for idx, score in sorted_indices]
        result.sort(key=lambda x: sentences.index(x[0]))
        
        return result
    
    def _calculate_sentence_score(self, sentence, all_words):
        """Calculate TF-IDF-like score for a sentence"""
        tokens = [t.lower() for t in word_tokenize(sentence) if t.isalpha()]
        word_freq = Counter(tokens)
        
        # Simple frequency-based score
        score = sum(word_freq.values()) / len(tokens) if tokens else 0
        return score
    
    def extract_key_sentences_tfidf(self, sentences, top_n=10):
        """
        Extract key sentences using simple TF approach
        
        Args:
            sentences: List of sentences
            top_n: Number of top sentences to return
            
        Returns:
            list: List of (sentence, score) tuples
        """
        if not sentences or len(sentences) == 0:
            return []
        
        # Calculate scores for each sentence based on word frequency
        scores = []
        for sent in sentences:
            score = self._calculate_sentence_score(sent, all_words=None)
            scores.append(score)
        
        # Get top indices
        sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_n]
        
        # Create result maintaining original order
        result = []
        for idx in sorted(sorted_indices):
            result.append((sentences[idx], float(scores[idx])))
        
        return result
    
    def extract_key_sentences_combined(self, sentences, keywords=None, top_n=10):
        """
        Extract key sentences using combined BM25 and TF-IDF
        
        Args:
            sentences: List of sentences
            keywords: Optional list of keywords
            top_n: Number of top sentences to return
            
        Returns:
            list: List of (sentence, score) tuples
        """
        if not sentences or len(sentences) == 0:
            return []
        
        # Get scores from both methods
        bm25_results = self.extract_key_sentences_bm25(sentences, top_n=len(sentences), keywords=keywords)
        tfidf_results = self.extract_key_sentences_tfidf(sentences, top_n=len(sentences))
        
        # Create score dictionaries
        bm25_scores = {sent: score for sent, score in bm25_results}
        tfidf_scores = {sent: score for sent, score in tfidf_results}
        
        # Normalize and combine scores
        bm25_max = max(bm25_scores.values()) if bm25_scores else 1
        tfidf_max = max(tfidf_scores.values()) if tfidf_scores else 1
        
        combined_scores = []
        for sent in sentences:
            bm25_norm = (bm25_scores.get(sent, 0) / bm25_max) if bm25_max > 0 else 0
            tfidf_norm = (tfidf_scores.get(sent, 0) / tfidf_max) if tfidf_max > 0 else 0
            combined_score = 0.5 * bm25_norm + 0.5 * tfidf_norm
            combined_scores.append((sent, combined_score))
        
        # Sort and return top N
        combined_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Maintain original order
        result = combined_scores[:top_n]
        result.sort(key=lambda x: sentences.index(x[0]))
        
        return result
    
    def extract_topics(self, sentences, num_topics=5):
        """
        Extract main topics from sentences
        
        Args:
            sentences: List of sentences
            num_topics: Number of topics to extract
            
        Returns:
            list: List of representative sentences for each topic
        """
        if not sentences or len(sentences) < num_topics:
            return sentences
        
        # Use TF-IDF to find diverse sentences
        return self.extract_key_sentences_tfidf(sentences, top_n=num_topics)
