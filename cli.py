"""
Command-line interface for PDF processing
Usage: python cli.py <pdf_path>
"""

import sys
import json
from pathlib import Path
import argparse
from src.orchestrator import TextbookQAExtractor


def save_results(results, pdf_name):
    """Save results to JSON file"""
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / f"{Path(pdf_name).stem}_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, default=str)
    
    return output_file


def print_results(results):
    """Print results in a formatted way"""
    
    print("\n" + "="*80)
    print("📊 DOCUMENT ANALYSIS")
    print("="*80)
    
    metadata = results['metadata']
    print(f"Total Pages: {metadata['total_pages']}")
    print(f"Title: {metadata['title'] or 'Unknown'}")
    print(f"Author: {metadata['author'] or 'Unknown'}")
    
    stats = results['statistics']
    print(f"\nStatistics:")
    print(f"  - Sentences: {stats['total_sentences']}")
    print(f"  - Tokens: {stats['total_tokens']}")
    
    # Key Sentences
    print("\n" + "="*80)
    print("📍 KEY SENTENCES & TOPICS")
    print("="*80)
    for i, item in enumerate(results['key_sentences'][:10], 1):
        print(f"\n{i}. {item['sentence'][:100]}...")
        print(f"   Score: {item['score']:.3f}")
    
    # Keywords
    print("\n" + "="*80)
    print("🔑 IMPORTANT KEYWORDS")
    print("="*80)
    keywords = results['important_keywords']
    for item in keywords[:20]:
        print(f"• {item['keyword']}: {item['score']:.3f}")
    
    # Questions Summary
    summary = results['summary']
    print("\n" + "="*80)
    print("❓ GENERATED QUESTIONS SUMMARY")
    print("="*80)
    print(f"MCQ Questions: {summary['mcq_count']}")
    print(f"True/False Questions: {summary['true_false_count']}")
    print(f"Fill-in-the-Blank Questions: {summary['fill_blank_count']}")
    print(f"Total Questions: {summary['total_questions']}")
    
    # MCQ Sample
    if results['questions']['mcq']:
        print("\n" + "="*80)
        print("📝 SAMPLE MCQ QUESTIONS")
        print("="*80)
        for i, q in enumerate(results['questions']['mcq'][:3], 1):
            print(f"\nQ{i}: {q['question']}")
            for j, opt in enumerate(q['options']):
                print(f"   {chr(65+j)}) {opt}")
            print(f"   Answer: {q['correct_answer']}")
    
    # True/False Sample
    if results['questions']['true_false']:
        print("\n" + "="*80)
        print("✔️ SAMPLE TRUE/FALSE QUESTIONS")
        print("="*80)
        for i, q in enumerate(results['questions']['true_false'][:3], 1):
            print(f"\nQ{i}: {q['question']}")
            print(f"   Answer: {q['correct_answer']}")
    
    # Fill-in-blank Sample
    if results['questions']['fill_blank']:
        print("\n" + "="*80)
        print("🎯 SAMPLE FILL-IN-THE-BLANK QUESTIONS")
        print("="*80)
        for i, q in enumerate(results['questions']['fill_blank'][:3], 1):
            print(f"\nQ{i}: {q['question']}")
            for j, opt in enumerate(q['options']):
                print(f"   {chr(65+j)}) {opt}")
            print(f"   Answer: {q['correct_answer']}")


def main():
    parser = argparse.ArgumentParser(
        description='Extract questions and key concepts from textbook PDFs'
    )
    parser.add_argument('pdf_path', help='Path to PDF file')
    parser.add_argument('--output', '-o', help='Output file path', default=None)
    parser.add_argument('--quiet', '-q', action='store_true', help='Suppress console output')
    
    args = parser.parse_args()
    
    pdf_path = Path(args.pdf_path)
    
    if not pdf_path.exists():
        print(f"❌ Error: File '{pdf_path}' not found")
        sys.exit(1)
    
    if pdf_path.suffix.lower() != '.pdf':
        print(f"❌ Error: File must be a PDF")
        sys.exit(1)
    
    print(f"📄 Processing: {pdf_path.name}")
    
    try:
        extractor = TextbookQAExtractor()
        results = extractor.process_pdf(str(pdf_path))
        
        if not args.quiet:
            print_results(results)
        
        # Save results
        output_file = save_results(results, pdf_path.name)
        print(f"\n💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
