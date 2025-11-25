"""
Text Processing Module
Cleans and preprocesses text content
"""

import re
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer


# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class TextProcessor:
    """Process and clean text content"""
    
    def __init__(self, language='english'):
        self.language = language
        self.stemmer = SnowballStemmer(language)
        self.stop_words = set(stopwords.words(language))
    
    def clean_text(self, text):
        """
        Clean text by removing special characters and extra whitespace
        
        Args:
            text: Raw text to clean
            
        Returns:
            str: Cleaned text
        """
        # Remove page markers and extra whitespace
        text = re.sub(r'--- Page \d+ ---', '', text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep periods for sentence boundary
        text = re.sub(r'[^a-zA-Z0-9\s\.\,\?\!\-\(\)\'"]', '', text)
        
        return text.strip()
    
    def extract_sentences(self, text):
        """
        Extract sentences from text
        
        Args:
            text: Text to process
            
        Returns:
            list: List of sentences
        """
        # Clean text first
        text = self.clean_text(text)
        
        # Tokenize into sentences
        sentences = sent_tokenize(text)
        
        # Filter out very short sentences
        sentences = [s.strip() for s in sentences if len(s.split()) > 3]
        
        return sentences
    
    def tokenize_words(self, text, remove_stopwords=False, stem=False):
        """
        Tokenize text into words
        
        Args:
            text: Text to tokenize
            remove_stopwords: Remove common words if True
            stem: Apply stemming if True
            
        Returns:
            list: List of tokens
        """
        # Convert to lowercase
        text = text.lower()
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove non-alphabetic tokens
        tokens = [t for t in tokens if t.isalpha()]
        
        # Remove stopwords if specified
        if remove_stopwords:
            tokens = [t for t in tokens if t not in self.stop_words]
        
        # Apply stemming if specified
        if stem:
            tokens = [self.stemmer.stem(t) for t in tokens]
        
        return tokens
    
    def preprocess(self, text, remove_stopwords=True, stem=True):
        """
        Complete preprocessing pipeline
        
        Args:
            text: Raw text
            remove_stopwords: Remove stopwords if True
            stem: Apply stemming if True
            
        Returns:
            dict: Dictionary with processed data
        """
        # Clean text
        clean_text = self.clean_text(text)
        
        # Extract sentences
        sentences = self.extract_sentences(clean_text)
        
        # Tokenize words
        tokens = self.tokenize_words(
            clean_text,
            remove_stopwords=remove_stopwords,
            stem=stem
        )
        
        return {
            'cleaned_text': clean_text,
            'sentences': sentences,
            'tokens': tokens,
            'sentence_count': len(sentences),
            'token_count': len(tokens)
        }
