"""
PDF Processing Module
Extracts text from PDF files
"""

import PyPDF2
from pathlib import Path


class PDFProcessor:
    """Process PDF files and extract text content"""
    
    def __init__(self):
        self.text_content = ""
        self.metadata = {}
    
    def extract_text(self, pdf_path):
        """
        Extract text from PDF file
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            str: Extracted text content
        """
        try:
            pdf_path = Path(pdf_path)
            
            if not pdf_path.exists():
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
            text_content = ""
            
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract metadata
                self.metadata = {
                    'total_pages': len(pdf_reader.pages),
                    'title': pdf_reader.metadata.title if pdf_reader.metadata else None,
                    'author': pdf_reader.metadata.author if pdf_reader.metadata else None,
                }
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text_content += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            self.text_content = text_content
            return text_content
        
        except Exception as e:
            raise Exception(f"Error extracting PDF text: {str(e)}")
    
    def get_metadata(self):
        """Get PDF metadata"""
        return self.metadata
    
    def get_text_by_page(self, pdf_path):
        """
        Extract text page by page
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            list: List of text content per page
        """
        pages_text = []
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    pages_text.append(page_text)
            
            return pages_text
        
        except Exception as e:
            raise Exception(f"Error extracting page text: {str(e)}")
