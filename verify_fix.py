from src.orchestrator import TextbookQAExtractor

extractor = TextbookQAExtractor()
results = extractor.process_pdf('data/Biology_Chapter_Comprehensive.pdf', num_mcq=5, num_tf=5, num_fill=5)

mcq_len = len(results["questions"]["mcq"])
tf_len = len(results["questions"]["true_false"])
fill_len = len(results["questions"]["fill_blank"])
total = mcq_len + tf_len + fill_len

print(f'\nFINAL RESULTS:')
print(f'MCQ: {mcq_len}/5 {"✓" if mcq_len == 5 else "✗"}')
print(f'True/False: {tf_len}/5 {"✓" if tf_len == 5 else "✗"}')
print(f'Fill-blank: {fill_len}/5 {"✓" if fill_len == 5 else "✗"}')
print(f'Total: {total}/15 {"✓" if total == 15 else "✗"}')
