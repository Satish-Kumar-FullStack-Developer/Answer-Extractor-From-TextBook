"""
Question Generator Module
Generates MCQs, True/False, and Fill-in-the-blank questions
"""

import random
from nltk.tokenize import word_tokenize
import re


class QuestionGenerator:
    """Generate different types of questions from text"""
    
    def __init__(self):
        self.questions = {
            'mcq': [],
            'true_false': [],
            'fill_blank': []
        }
    
    def generate_mcq(self, sentence, keywords, num_options=4, keyword_index=0):
        """
        Generate multiple choice question
        
        Args:
            sentence: Statement to convert into question
            keywords: List of important keywords/terms
            num_options: Number of answer options
            keyword_index: Which keyword to use (for reusing same sentence with different keywords)
            
        Returns:
            dict: MCQ with question, options, and correct answer
        """
        try:
            # Find answer word from keywords that appears in sentence
            # Use keyword_index to allow multiple questions from same sentence
            available_keywords = [kw for kw in keywords if kw.lower() in sentence.lower()]
            
            if not available_keywords:
                return None
            
            # Use keyword_index to cycle through available keywords
            answer = available_keywords[keyword_index % len(available_keywords)]
            
            # Create question by replacing answer with blank
            question_text = re.sub(
                rf'\b{re.escape(answer)}\b',
                '________',
                sentence,
                flags=re.IGNORECASE
            )
            
            # Generate wrong options
            wrong_options = []
            for keyword in keywords:
                if keyword.lower() != answer.lower() and keyword not in wrong_options:
                    wrong_options.append(keyword)
                    if len(wrong_options) >= num_options - 1:
                        break
            
            # If not enough wrong options, generate generic ones
            while len(wrong_options) < num_options - 1:
                generic_options = [
                    "None of the above",
                    "All of the above",
                    "Unknown",
                    "Other concept"
                ]
                for opt in generic_options:
                    if opt not in wrong_options:
                        wrong_options.append(opt)
                        if len(wrong_options) >= num_options - 1:
                            break
            
            # Create options list
            options = [answer] + wrong_options[:num_options-1]
            random.shuffle(options)
            
            correct_index = options.index(answer)
            
            return {
                'type': 'MCQ',
                'question': question_text,
                'options': options,
                'correct_answer': answer,
                'correct_option_index': correct_index,
                'source_sentence': sentence
            }
        except Exception as e:
            # Debug: print the error
            print(f"  Error generating MCQ: {str(e)}")
            return None
    
    def generate_true_false(self, sentence, keywords):
        """
        Generate True/False question
        
        Args:
            sentence: Statement to convert into T/F question
            keywords: List of important keywords
            
        Returns:
            dict: T/F question with correct answer
        """
        # Randomly decide if answer is True or False
        is_true = random.choice([True, False])
        
        if is_true:
            question_text = sentence
        else:
            # Modify sentence to make it false
            question_text = self._modify_sentence_false(sentence, keywords)
        
        return {
            'type': 'True/False',
            'question': question_text,
            'correct_answer': 'True' if is_true else 'False',
            'source_sentence': sentence
        }
    
    def _modify_sentence_false(self, sentence, keywords):
        """Modify sentence to make it false"""
        modifications = [
            lambda s: s.replace('is', 'is not') if 'is' in s else s,
            lambda s: s.replace('was', 'was not') if 'was' in s else s,
            lambda s: self._negate_with_not(s),
            lambda s: self._reverse_statement(s),
            lambda s: self._change_number(s)
        ]
        
        for mod in modifications:
            modified = mod(sentence)
            if modified != sentence:
                return modified
        
        return sentence
    
    def _negate_with_not(self, sentence):
        """Add 'not' to negate sentence"""
        if 'not' not in sentence.lower():
            # Insert 'not' before main verb
            verbs = ['is', 'are', 'was', 'were', 'has', 'have', 'can', 'will']
            for verb in verbs:
                if f' {verb} ' in sentence.lower():
                    idx = sentence.lower().index(f' {verb} ') + len(verb) + 1
                    return sentence[:idx] + 'not ' + sentence[idx:]
        return sentence
    
    def _reverse_statement(self, sentence):
        """Reverse/contradict the statement"""
        contradictions = {
            'increases': 'decreases',
            'increases': 'decreases',
            'positive': 'negative',
            'above': 'below',
            'more': 'less',
            'higher': 'lower'
        }
        
        for word, opposite in contradictions.items():
            if word in sentence.lower():
                return sentence.replace(word, opposite)
        
        return sentence
    
    def _change_number(self, sentence):
        """Change numbers in sentence"""
        numbers = re.findall(r'\d+', sentence)
        if numbers:
            num = int(numbers[0])
            new_num = num * 2 if num > 0 else num + 10
            return sentence.replace(str(num), str(new_num), 1)
        return sentence
    
    def generate_fill_blank(self, sentence, keywords):
        """
        Generate fill-in-the-blank question
        
        Args:
            sentence: Statement with a word to blank out
            keywords: List of possible answers
            
        Returns:
            dict: Fill-in-the-blank question with options
        """
        # Find the best word to blank out (usually a keyword)
        best_word = None
        for keyword in keywords:
            if keyword.lower() in sentence.lower():
                best_word = keyword
                break
        
        if not best_word:
            # Use a reasonable word
            words = [w for w in sentence.split() if len(w) > 4]
            if words:
                best_word = words[0].rstrip('.,!?')
            else:
                return None
        
        # Create question
        question_text = re.sub(
            rf'\b{re.escape(best_word)}\b',
            '________',
            sentence,
            flags=re.IGNORECASE
        )
        
        # Create answer options
        options = [best_word]
        for kw in keywords:
            if kw.lower() != best_word.lower() and kw not in options:
                options.append(kw)
                if len(options) >= 4:
                    break
        
        random.shuffle(options)
        
        return {
            'type': 'Fill in the Blank',
            'question': question_text,
            'options': options,
            'correct_answer': best_word,
            'source_sentence': sentence
        }
    
    def generate_questions_from_content(self, sentences, keywords, num_mcq=5, num_tf=5, num_fill=5):
        """
        Generate all types of questions from content
        ALWAYS generates exactly the requested number of questions by reusing sentences
        
        Args:
            sentences: List of sentences
            keywords: List of important keywords
            num_mcq: Number of MCQ questions to generate (EXACT)
            num_tf: Number of True/False questions to generate (EXACT)
            num_fill: Number of Fill-in-the-blank questions to generate (EXACT)
            
        Returns:
            dict: Dictionary with all question types and capacity info
        """
        self.questions = {'mcq': [], 'true_false': [], 'fill_blank': []}
        
        if not sentences or not keywords:
            return self.questions
        
        available_sentences = len(sentences)
        total_requested = num_mcq + num_tf + num_fill
        
        # Check capacity - warn if not enough sentences
        if available_sentences < total_requested:
            capacity_per_type = available_sentences // 3
            print(f"\n⚠️  WARNING: Content has only {available_sentences} sentences")
            print(f"   Requested: {num_mcq} MCQ + {num_tf} T/F + {num_fill} Fill = {total_requested} total")
            print(f"   Recommended capacity: ~{capacity_per_type} per type")
            print(f"   Will attempt to generate requested amount by reusing sentences...")
        
        # Generate MCQs - keep trying until we get exact count (reuse sentences if needed)
        mcq_count = 0
        sentence_idx = 0
        keyword_idx = 0
        attempts = 0
        while mcq_count < num_mcq and attempts < available_sentences * 10:
            sent = sentences[sentence_idx % available_sentences]
            mcq = self.generate_mcq(sent, keywords, keyword_index=keyword_idx)
            if mcq:
                self.questions['mcq'].append(mcq)
                mcq_count += 1
                keyword_idx += 1
            sentence_idx += 1
            attempts += 1
        
        # Generate True/False - keep trying until we get exact count (reuse sentences if needed)
        tf_count = 0
        sentence_idx = 0
        attempts = 0
        while tf_count < num_tf and attempts < available_sentences * 5:
            sent = sentences[sentence_idx % available_sentences]
            tf = self.generate_true_false(sent, keywords)
            if tf:
                self.questions['true_false'].append(tf)
                tf_count += 1
            sentence_idx += 1
            attempts += 1
        
        # Generate Fill-in-the-blank - keep trying until we get exact count (reuse sentences if needed)
        fill_count = 0
        sentence_idx = 0
        attempts = 0
        while fill_count < num_fill and attempts < available_sentences * 5:
            sent = sentences[sentence_idx % available_sentences]
            fill = self.generate_fill_blank(sent, keywords)
            if fill:
                self.questions['fill_blank'].append(fill)
                fill_count += 1
            sentence_idx += 1
            attempts += 1
        
        # Add capacity info
        self.capacity_info = {
            'available_sentences': available_sentences,
            'requested_total': total_requested,
            'generated_total': mcq_count + tf_count + fill_count,
            'is_limited': available_sentences < total_requested
        }
        
        return self.questions
    
    def get_questions_summary(self):
        """Get summary of generated questions"""
        return {
            'mcq_count': len(self.questions['mcq']),
            'true_false_count': len(self.questions['true_false']),
            'fill_blank_count': len(self.questions['fill_blank']),
            'total_questions': sum(len(q) for q in self.questions.values())
        }
    
    def get_capacity_info(self):
        """Get capacity information about the content"""
        if hasattr(self, 'capacity_info'):
            return self.capacity_info
        return {'available_sentences': 0, 'requested_total': 0, 'is_limited': False}
