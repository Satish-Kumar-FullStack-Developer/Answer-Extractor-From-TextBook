"""
Sample usage script demonstrating the AI Question Extractor
"""

from src.orchestrator import TextbookQAExtractor
import json
from pathlib import Path


def example_basic_usage():
    """Basic usage example"""
    print("=" * 80)
    print("EXAMPLE 1: Basic Usage")
    print("=" * 80)
    
    # Initialize extractor
    extractor = TextbookQAExtractor()
    
    # Process a PDF
    pdf_path = "data/sample_chapter.pdf"  # Replace with your PDF
    
    if Path(pdf_path).exists():
        results = extractor.process_pdf(pdf_path)
        
        # Print summary
        print(f"\nProcessed: {pdf_path}")
        print(f"Pages: {results['metadata']['total_pages']}")
        print(f"Sentences: {results['statistics']['total_sentences']}")
        print(f"Questions Generated: {results['summary']['total_questions']}")
        
        # Print top keywords
        print("\nTop 5 Keywords:")
        for kw in results['important_keywords'][:5]:
            print(f"  - {kw['keyword']}: {kw['score']:.3f}")
    else:
        print(f"Please add a PDF to {pdf_path}")


def example_question_types():
    """Example showing different question types"""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Different Question Types")
    print("=" * 80)
    
    extractor = TextbookQAExtractor()
    pdf_path = "data/sample_chapter.pdf"
    
    if Path(pdf_path).exists():
        results = extractor.process_pdf(pdf_path)
        
        # MCQ Example
        if results['questions']['mcq']:
            print("\n📝 MCQ Example:")
            mcq = results['questions']['mcq'][0]
            print(f"Q: {mcq['question']}")
            for i, opt in enumerate(mcq['options']):
                print(f"  {chr(65+i)}) {opt}")
            print(f"A: {mcq['correct_answer']}")
        
        # True/False Example
        if results['questions']['true_false']:
            print("\n✔️ True/False Example:")
            tf = results['questions']['true_false'][0]
            print(f"Q: {tf['question']}")
            print(f"A: {tf['correct_answer']}")
        
        # Fill-in-blank Example
        if results['questions']['fill_blank']:
            print("\n🎯 Fill-in-the-Blank Example:")
            fb = results['questions']['fill_blank'][0]
            print(f"Q: {fb['question']}")
            for i, opt in enumerate(fb['options']):
                print(f"  {opt}", end="  ")
            print(f"\nA: {fb['correct_answer']}")


def example_export_results():
    """Example showing how to export results"""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Exporting Results")
    print("=" * 80)
    
    extractor = TextbookQAExtractor()
    pdf_path = "data/sample_chapter.pdf"
    
    if Path(pdf_path).exists():
        results = extractor.process_pdf(pdf_path)
        
        # Export as JSON
        output_file = "sample_output.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"✓ Results exported to {output_file}")
        print(f"  File size: {Path(output_file).stat().st_size / 1024:.2f} KB")


def example_detailed_analysis():
    """Example showing detailed analysis"""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Detailed Analysis")
    print("=" * 80)
    
    extractor = TextbookQAExtractor()
    pdf_path = "data/sample_chapter.pdf"
    
    if Path(pdf_path).exists():
        results = extractor.process_pdf(pdf_path)
        analysis = extractor.get_detailed_analysis()
        
        print("\nText Statistics:")
        for key, value in analysis['text_statistics'].items():
            print(f"  {key}: {value}")
        
        print("\nTop Keywords:")
        for kw in analysis['top_keywords'][:10]:
            print(f"  - {kw}")
        
        print("\nKey Topics:")
        for i, topic in enumerate(analysis['key_topics'][:5], 1):
            print(f"  {i}. {topic[:80]}...")


if __name__ == "__main__":
    print("\n" + "🚀" * 40)
    print("AI Question Extractor - Usage Examples")
    print("🚀" * 40)
    
    # Run examples
    example_basic_usage()
    example_question_types()
    example_export_results()
    example_detailed_analysis()
    
    print("\n" + "=" * 80)
    print("To use with your own PDF:")
    print("1. Place PDF in 'data/' folder")
    print("2. Modify the pdf_path in examples above")
    print("3. Or use: python cli.py <pdf_path>")
    print("4. Or use web interface: streamlit run app.py")
    print("=" * 80)
