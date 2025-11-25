#!/usr/bin/env python
"""
Quick Verification Script
Tests the system is working and generates sample output
"""

import sys
from pathlib import Path

def main():
    print("=" * 60)
    print("🔍 AI Question Extractor - Quick Verification")
    print("=" * 60)
    print()
    
    # Test 1: Check venv
    print("1️⃣  Checking Python environment...")
    print(f"   Python: {sys.executable}")
    print(f"   Version: {sys.version.split()[0]}")
    
    # Test 2: Check dependencies
    print("\n2️⃣  Checking dependencies...")
    required_modules = [
        'PyPDF2', 'nltk', 'rank_bm25', 'streamlit', 'numpy', 'pandas'
    ]
    
    all_good = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✓ {module}")
        except ImportError:
            print(f"   ✗ {module} - MISSING!")
            all_good = False
    
    if not all_good:
        print("\n❌ Some dependencies missing. Run: pip install -r requirements.txt")
        return False
    
    # Test 3: Check files
    print("\n3️⃣  Checking project files...")
    required_files = [
        'src/__init__.py',
        'src/pdf_processor.py',
        'src/text_processor.py',
        'src/keyword_extractor.py',
        'src/topic_extractor.py',
        'src/question_generator.py',
        'src/orchestrator.py',
        'app.py',
        'cli.py',
    ]
    
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file} - MISSING!")
            all_good = False
    
    if not all_good:
        print("\n❌ Some files missing!")
        return False
    
    # Test 4: Run imports
    print("\n4️⃣  Testing module imports...")
    try:
        from src.orchestrator import TextbookQAExtractor
        print("   ✓ All modules imported successfully")
    except Exception as e:
        print(f"   ✗ Import error: {e}")
        return False
    
    # Test 5: Test with sample PDF
    print("\n5️⃣  Testing with sample PDF...")
    sample_pdf = Path("data/sample_textbook.pdf")
    
    if not sample_pdf.exists():
        print(f"   ⚠️  Sample PDF not found: {sample_pdf}")
        print("   Creating sample PDF...")
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from reportlab.lib.units import inch
        
        Path("data").mkdir(exist_ok=True)
        c = canvas.Canvas(str(sample_pdf), pagesize=letter)
        width, height = letter
        
        c.setFont('Helvetica-Bold', 16)
        c.drawString(1*inch, height - 1*inch, 'Sample Chapter')
        
        c.setFont('Helvetica', 11)
        y_pos = height - 1.5*inch
        sample_text = [
            "This is a sample chapter for testing the system.",
            "It contains multiple sentences for analysis.",
            "The system extracts keywords and topics automatically.",
        ]
        
        for line in sample_text:
            c.drawString(1*inch, y_pos, line)
            y_pos -= 0.25*inch
        
        c.save()
        print(f"   ✓ Sample PDF created: {sample_pdf}")
    else:
        print(f"   ✓ Sample PDF found: {sample_pdf}")
    
    # Test 6: Extract from sample
    print("\n6️⃣  Processing sample PDF...")
    try:
        extractor = TextbookQAExtractor()
        results = extractor.process_pdf(str(sample_pdf))
        
        print(f"   ✓ Processed successfully")
        print(f"      - Keywords found: {len(results['important_keywords'])}")
        print(f"      - Key sentences: {len(results['key_sentences'])}")
        print(f"      - MCQ questions: {results['summary']['mcq_count']}")
        print(f"      - T/F questions: {results['summary']['true_false_count']}")
        print(f"      - Fill-blank: {results['summary']['fill_blank_count']}")
    except Exception as e:
        print(f"   ✗ Processing error: {e}")
        return False
    
    # Success!
    print("\n" + "=" * 60)
    print("✅ ALL CHECKS PASSED - System is ready!")
    print("=" * 60)
    print("\n🚀 Next steps:")
    print("   1. Start Streamlit: streamlit run app.py")
    print("   2. Open browser: http://localhost:8501")
    print("   3. Upload a PDF file")
    print("   4. View results and download")
    print("\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
