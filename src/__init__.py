"""
Main Orchestrator Module
Combines all components to process PDF and generate questions
"""

from src.pdf_processor import PDFProcessor
from src.text_processor import TextProcessor
from src.keyword_extractor import KeywordExtractor
from src.topic_extractor import TopicExtractor
from src.question_generator import QuestionGenerator


class TextbookQAExtractor:
    """Main orchestrator for PDF processing and question generation"""
    
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.text_processor = TextProcessor()
        self.keyword_extractor = KeywordExtractor(max_features=100)
        self.topic_extractor = TopicExtractor()
        self.question_generator = QuestionGenerator()
        
        self.raw_text = None
        self.processed_data = None
        self.keywords = None
        self.key_sentences = None
        self.questions = None
    
    def process_pdf(self, pdf_path):
        """
        Complete pipeline: Extract text, process, and generate questions
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            dict: Complete extraction and analysis results
        """
        try:
            # Step 1: Extract text from PDF
            print("📄 Extracting text from PDF...")
            self.raw_text = self.pdf_processor.extract_text(pdf_path)
            metadata = self.pdf_processor.get_metadata()
            
            # Step 2: Process and clean text
            print("🔄 Processing text...")
            self.processed_data = self.text_processor.preprocess(
                self.raw_text,
                remove_stopwords=True,
                stem=True
            )
            
            sentences = self.processed_data['sentences']
            
            # Step 3: Extract keywords
            print("🔑 Extracting keywords...")
            self.keywords = self.keyword_extractor.extract_keywords_by_sentence(
                sentences,
                top_n=30
            )
            
            # Step 4: Extract key sentences and topics
            print("📍 Identifying key sentences and topics...")
            self.key_sentences = self.topic_extractor.extract_key_sentences_combined(
                sentences,
                keywords=[kw[0] for kw in self.keywords],
                top_n=15
            )
            
            # Step 5: Generate questions
            print("❓ Generating questions...")
            keywords_list = [kw[0] for kw, _ in self.keywords]
            self.questions = self.question_generator.generate_questions_from_content(
                sentences,
                keywords_list,
                num_mcq=5,
                num_tf=5,
                num_fill=5
            )
            
            # Compile results
            results = {
                'metadata': metadata,
                'statistics': {
                    'total_sentences': self.processed_data['sentence_count'],
                    'total_tokens': self.processed_data['token_count'],
                },
                'key_sentences': [
                    {'sentence': sent, 'score': score}
                    for sent, score in self.key_sentences
                ],
                'important_keywords': [
                    {'keyword': kw[0], 'score': float(kw[1])}
                    for kw, _ in self.keywords[:20]
                ],
                'questions': self.questions,
                'summary': self.question_generator.get_questions_summary()
            }
            
            print("✅ Processing complete!")
            return results
        
        except Exception as e:
            print(f"❌ Error processing PDF: {str(e)}")
            raise
    
    def get_detailed_analysis(self):
        """Get detailed analysis of processed content"""
        if not self.processed_data:
            return None
        
        return {
            'text_statistics': {
                'sentences': self.processed_data['sentence_count'],
                'tokens': self.processed_data['token_count'],
            },
            'top_keywords': [kw[0] for kw, _ in self.keywords[:10]] if self.keywords else [],
            'key_topics': [sent for sent, _ in self.key_sentences] if self.key_sentences else [],
            'questions_breakdown': self.question_generator.get_questions_summary()
        }
