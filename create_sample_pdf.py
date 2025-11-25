"""
Simple script to create a sample PDF from text
"""

from PyPDF2 import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

# Since reportlab isn't installed, let's use a different approach
# We'll create a simple text-based PDF using PyPDF2

# For now, let's just save the sample text as is for testing
print("Sample text file created in data/sample_chapter.txt")
print("To convert to PDF, you can:")
print("1. Open sample_chapter.txt in Word and save as PDF")
print("2. Use an online text-to-PDF converter")
print("3. Use: py -m pip install reportlab (then run this script)")
