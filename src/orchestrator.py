"""
Main Orchestrator Module
Combines all components to process PDF and generate questions
"""

from .pdf_processor import PDFProcessor
from .text_processor import TextProcessor
from .keyword_extractor import KeywordExtractor
from .topic_extractor import TopicExtractor
from .question_generator import QuestionGenerator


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
    
    def process_pdf(self, pdf_path, num_mcq=5, num_tf=5, num_fill=5):
        """
        Complete pipeline: Extract text, process, and generate questions
        
        Args:
            pdf_path: Path to PDF file
            num_mcq: Number of MCQ questions to generate
            num_tf: Number of True/False questions to generate
            num_fill: Number of Fill-in-the-blank questions to generate
            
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
            
            # Step 5: Generate questions with specified counts
            print("❓ Generating questions...")
            keywords_list = [kw[0] for kw in self.keywords] if self.keywords else []
            self.questions = self.question_generator.generate_questions_from_content(
                sentences,
                keywords_list,
                num_mcq=num_mcq,
                num_tf=num_tf,
                num_fill=num_fill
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
                    for kw in self.keywords[:20]
                ],
                'questions': self.questions,
                'summary': self.question_generator.get_questions_summary(),
                'capacity': self.question_generator.get_capacity_info()
            }
            
            print("✅ Processing complete!")
            return results
        
        except Exception as e:
            print(f"❌ Error processing PDF: {str(e)}")
            raise
    
    def process_text(self, raw_text, source_name="Text Input", num_mcq=5, num_tf=5, num_fill=5):
        """
        Process raw text and generate questions
        
        Args:
            raw_text: Raw text content
            source_name: Name of the source (for metadata)
            num_mcq: Number of MCQ questions to generate
            num_tf: Number of True/False questions to generate
            num_fill: Number of Fill-in-the-blank questions to generate
            
        Returns:
            dict: Complete extraction and analysis results
        """
        try:
            # Step 1: Store raw text
            print("📝 Processing text input...")
            self.raw_text = raw_text
            
            # Metadata for text input
            metadata = {
                'total_pages': 1,
                'title': source_name,
                'author': 'Text Input',
            }
            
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
            
            # Step 5: Generate questions with specified counts
            print("❓ Generating questions...")
            keywords_list = [kw[0] for kw in self.keywords] if self.keywords else []
            self.questions = self.question_generator.generate_questions_from_content(
                sentences,
                keywords_list,
                num_mcq=num_mcq,
                num_tf=num_tf,
                num_fill=num_fill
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
                    for kw in self.keywords[:20]
                ],
                'questions': self.questions,
                'summary': self.question_generator.get_questions_summary(),
                'capacity': self.question_generator.get_capacity_info()
            }
            
            print("✅ Processing complete!")
            return results
        
        except Exception as e:
            print(f"❌ Error processing text: {str(e)}")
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
