"""
Streamlit Web Application
Interactive UI for PDF upload and question generation
"""

import streamlit as st
import os
from pathlib import Path
import json
from src.orchestrator import TextbookQAExtractor


# Page configuration
st.set_page_config(
    page_title="📚 AI Question Extractor from Textbook",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.1em;
        margin-bottom: 30px;
    }
    .feature-box {
        padding: 20px;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin: 10px 0;
    }
    .question-box {
        padding: 15px;
        border-left: 4px solid #1f77b4;
        background-color: #f9f9f9;
        margin: 10px 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)


def save_upload(uploaded_file):
    """Save uploaded PDF file"""
    temp_dir = Path("temp_uploads")
    temp_dir.mkdir(exist_ok=True)
    
    file_path = temp_dir / uploaded_file.name
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return str(file_path)


def display_mcq(question_data, index):
    """Display MCQ question"""
    st.markdown(f"### ❓ MCQ Question {index + 1}")
    st.write(f"**Q: {question_data['question']}**")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        options = question_data['options']
        for i, option in enumerate(options):
            st.write(f"   {chr(65+i)}) {option}")
    
    with col2:
        if st.checkbox(f"Show answer (MCQ {index+1})", key=f"mcq_ans_{index}"):
            st.success(f"✓ {question_data['correct_answer']}")


def display_true_false(question_data, index):
    """Display True/False question"""
    st.markdown(f"### ❓ True/False Question {index + 1}")
    st.write(f"**Q: {question_data['question']}**")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("   A) True")
        st.write("   B) False")
    
    with col2:
        if st.checkbox(f"Show answer (T/F {index+1})", key=f"tf_ans_{index}"):
            st.success(f"✓ {question_data['correct_answer']}")


def display_fill_blank(question_data, index):
    """Display Fill-in-the-blank question"""
    st.markdown(f"### ❓ Fill in the Blank {index + 1}")
    st.write(f"**Q: {question_data['question']}**")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("**Options:**")
        for i, option in enumerate(question_data['options']):
            st.write(f"   {chr(65+i)}) {option}")
    
    with col2:
        if st.checkbox(f"Show answer (Fill {index+1})", key=f"fill_ans_{index}"):
            st.success(f"✓ {question_data['correct_answer']}")


def main():
    # Initialize session state for tracking settings
    if 'last_settings' not in st.session_state:
        st.session_state.last_settings = (5, 5, 5)
    if 'last_file' not in st.session_state:
        st.session_state.last_file = None
    if 'last_text' not in st.session_state:
        st.session_state.last_text = None
    if 'force_regenerate' not in st.session_state:
        st.session_state.force_regenerate = False
    
    # Header
    st.markdown("<div class='main-title'>📚 AI Question Extractor from Textbook</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Extract Key Concepts & Auto-Generate Assessment Questions • No LLM Required</div>", unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Settings")
        num_mcq = st.slider("Number of MCQ Questions", 3, 15, 5)
        num_tf = st.slider("Number of True/False Questions", 3, 15, 5)
        num_fill = st.slider("Number of Fill-in-the-Blank", 3, 15, 5)
        
        # Force regenerate button
        if st.button("🔄 Regenerate Questions", key="regenerate_btn"):
            st.session_state.force_regenerate = True
        
        st.markdown("---")
        st.markdown("## 📌 About")
        st.info("""
        **Features:**
        • Extract key sentences & topics
        • Identify important keywords
        • Generate MCQs automatically
        • Create True/False questions
        • Build Fill-in-the-blank exercises
        
        **Technology:**
        • TF-IDF for keyword extraction
        • BM25 for topic identification
        • No LLM/paid API needed
        """)
    
    # Main content
    st.markdown("### 📤 Choose Input Method")
    
    # Tabs for different input methods
    tab1, tab2 = st.tabs(["📁 Upload PDF", "✏️ Paste Text"])
    
    uploaded_file = None
    input_text = None
    
    with tab1:
        st.markdown("Upload a PDF file to extract and analyze")
        uploaded_file = st.file_uploader("Choose a PDF file", type=['pdf'])
    
    with tab2:
        st.markdown("Paste your text content directly")
        input_text = st.text_area(
            "Enter your text here",
            height=200,
            placeholder="Paste or type your textbook chapter, article, or any educational content here...",
            label_visibility="collapsed"
        )
    
    current_settings = (num_mcq, num_tf, num_fill)
    settings_changed = current_settings != st.session_state.last_settings
    
    # DEBUG: Print current settings
    st.sidebar.write(f"**Current Settings:** {num_mcq} MCQ | {num_tf} T/F | {num_fill} Fill")
    st.sidebar.write(f"**Last Settings:** {st.session_state.last_settings[0]} MCQ | {st.session_state.last_settings[1]} T/F | {st.session_state.last_settings[2]} Fill")
    st.sidebar.write(f"**Settings Changed:** {settings_changed}")
    st.sidebar.write(f"**Force Regenerate:** {st.session_state.force_regenerate}")
    
    if uploaded_file is not None:
        file_changed = uploaded_file.name != st.session_state.last_file
        
        print(f"\n=== PDF PROCESSING ===")
        print(f"File changed: {file_changed}, Settings changed: {settings_changed}, Force regenerate: {st.session_state.force_regenerate}")
        print(f"Current settings: MCQ={num_mcq}, T/F={num_tf}, Fill={num_fill}")
        print(f"Last settings: MCQ={st.session_state.last_settings[0]}, T/F={st.session_state.last_settings[1]}, Fill={st.session_state.last_settings[2]}")
        
        if file_changed or settings_changed or st.session_state.force_regenerate:
            print(f">>> REGENERATING with settings: MCQ={num_mcq}, T/F={num_tf}, Fill={num_fill}")
            with st.spinner("🔄 Processing your PDF..."):
                file_path = save_upload(uploaded_file)
                extractor = TextbookQAExtractor()
                
                try:
                    results = extractor.process_pdf(
                        file_path,
                        num_mcq=num_mcq,
                        num_tf=num_tf,
                        num_fill=num_fill
                    )
                    
                    print(f">>> Generated: MCQ={len(results['questions']['mcq'])}, T/F={len(results['questions']['true_false'])}, Fill={len(results['questions']['fill_blank'])}")
                    
                    # Check capacity
                    capacity = results.get('capacity', {})
                    if capacity.get('is_limited'):
                        st.warning(f"⚠️ **Limited Content**: Only {capacity.get('available_sentences')} sentences available. Recommended max per type: ~{capacity.get('available_sentences')//3}. Generating requested questions by reusing content.")
                    
                    st.session_state.results = results
                    st.session_state.file_path = file_path
                    st.session_state.last_file = uploaded_file.name
                    st.session_state.last_settings = current_settings
                    st.session_state.force_regenerate = False
                    
                    st.success("✅ PDF processed successfully!")
                    
                except Exception as e:
                    st.error(f"❌ Error processing PDF: {str(e)}")
                    st.info("Please make sure your PDF contains readable text content.")
        
        if 'results' in st.session_state:
            results = st.session_state.results
            
            # Display metadata and statistics
            st.markdown("---")
            st.markdown("## 📊 Document Analysis")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Pages", results['metadata']['total_pages'])
            with col2:
                st.metric("Sentences Extracted", results['statistics']['total_sentences'])
            with col3:
                st.metric("Tokens Processed", results['statistics']['total_tokens'])
            
            # Key sentences
            st.markdown("---")
            st.markdown("## 🔑 Key Sentences & Topics")
            for i, item in enumerate(results['key_sentences'][:8], 1):
                with st.expander(f"Topic {i} (Score: {item['score']:.3f})"):
                    st.write(item['sentence'])
            
            # Important keywords
            st.markdown("---")
            st.markdown("## 🏷️ Important Keywords")
            col1, col2, col3 = st.columns(3)
            keywords = results['important_keywords']
            
            for idx, item in enumerate(keywords[:15]):
                col = [col1, col2, col3][idx % 3]
                with col:
                    st.write(f"• **{item['keyword']}** ({item['score']:.3f})")
            
            # Generated Questions
            st.markdown("---")
            st.markdown("## ❓ Auto-Generated Assessment Questions")
            
            st.markdown(f"### 📈 Summary")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("MCQ", results['summary']['mcq_count'])
            with col2:
                st.metric("True/False", results['summary']['true_false_count'])
            with col3:
                st.metric("Fill-in-Blank", results['summary']['fill_blank_count'])
            with col4:
                st.metric("Total", results['summary']['total_questions'])
            
            # Display MCQ Questions
            if results['questions']['mcq']:
                st.markdown("---")
                st.markdown("### 📝 Multiple Choice Questions")
                for i, q in enumerate(results['questions']['mcq']):
                    with st.container():
                        display_mcq(q, i)
                        st.markdown("---")
            
            # Display True/False Questions
            if results['questions']['true_false']:
                st.markdown("---")
                st.markdown("### ✔️ True/False Questions")
                for i, q in enumerate(results['questions']['true_false']):
                    with st.container():
                        display_true_false(q, i)
                        st.markdown("---")
            
            # Display Fill-in-the-blank Questions
            if results['questions']['fill_blank']:
                st.markdown("---")
                st.markdown("### 🎯 Fill in the Blank Questions")
                for i, q in enumerate(results['questions']['fill_blank']):
                    with st.container():
                        display_fill_blank(q, i)
                        st.markdown("---")
            
            # Download results
            st.markdown("---")
            st.markdown("## 💾 Download Results")
            
            results_json = json.dumps(results, indent=2, default=str)
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    label="📥 Download as JSON",
                    data=results_json,
                    file_name=f"questions_{Path(uploaded_file.name).stem}.json",
                    mime="application/json"
                )
            
            with col2:
                # Create a text format for easy viewing
                text_output = f"""# AI-Generated Questions from: {uploaded_file.name}

## Document Statistics
- Total Pages: {results['metadata']['total_pages']}
- Sentences: {results['statistics']['total_sentences']}
- Tokens: {results['statistics']['total_tokens']}

## Key Topics
{chr(10).join(f"• {item['sentence']}" for item in results['key_sentences'][:10])}

## Important Keywords
{chr(10).join(f"• {item['keyword']} ({item['score']:.3f})" for item in results['important_keywords'][:20])}

## MCQ Questions
"""
                for i, q in enumerate(results['questions']['mcq'], 1):
                    text_output += f"\n{i}. {q['question']}\n"
                    for j, opt in enumerate(q['options']):
                        text_output += f"   {chr(65+j)}) {opt}\n"
                    text_output += f"   Answer: {q['correct_answer']}\n"
                
                text_output += "\n## True/False Questions\n"
                for i, q in enumerate(results['questions']['true_false'], 1):
                    text_output += f"\n{i}. {q['question']}\n"
                    text_output += f"   Answer: {q['correct_answer']}\n"
                
                text_output += "\n## Fill in the Blank Questions\n"
                for i, q in enumerate(results['questions']['fill_blank'], 1):
                    text_output += f"\n{i}. {q['question']}\n"
                    for j, opt in enumerate(q['options']):
                        text_output += f"   {chr(65+j)}) {opt}\n"
                    text_output += f"   Answer: {q['correct_answer']}\n"
                
                st.download_button(
                    label="📄 Download as Text",
                    data=text_output,
                    file_name=f"questions_{Path(uploaded_file.name).stem}.txt",
                    mime="text/plain"
                )
            
            # Cleanup
            if os.path.exists(file_path):
                os.remove(file_path)
    
    elif input_text and input_text.strip():
        text_changed = input_text != st.session_state.last_text
        
        print(f"\n=== TEXT PROCESSING ===")
        print(f"Text changed: {text_changed}, Settings changed: {settings_changed}, Force regenerate: {st.session_state.force_regenerate}")
        print(f"Current settings: MCQ={num_mcq}, T/F={num_tf}, Fill={num_fill}")
        print(f"Last settings: MCQ={st.session_state.last_settings[0]}, T/F={st.session_state.last_settings[1]}, Fill={st.session_state.last_settings[2]}")
        
        if text_changed or settings_changed or st.session_state.force_regenerate:
            print(f">>> REGENERATING with settings: MCQ={num_mcq}, T/F={num_tf}, Fill={num_fill}")
            with st.spinner("🔄 Processing your text..."):
                extractor = TextbookQAExtractor()
                
                try:
                    results = extractor.process_text(
                        input_text, 
                        source_name="Text Input",
                        num_mcq=num_mcq,
                        num_tf=num_tf,
                        num_fill=num_fill
                    )
                    
                    print(f">>> Generated: MCQ={len(results['questions']['mcq'])}, T/F={len(results['questions']['true_false'])}, Fill={len(results['questions']['fill_blank'])}")
                    
                    # Check capacity
                    capacity = results.get('capacity', {})
                    if capacity.get('is_limited'):
                        st.warning(f"⚠️ **Limited Content**: Only {capacity.get('available_sentences')} sentences available. Recommended max per type: ~{capacity.get('available_sentences')//3}. Generating requested questions by reusing content.")
                    
                    st.session_state.results = results
                    st.session_state.last_text = input_text
                    st.session_state.last_settings = current_settings
                    st.session_state.force_regenerate = False
                    
                    st.success("✅ Text processed successfully!")
                    
                except Exception as e:
                    st.error(f"❌ Error processing text: {str(e)}")
                    st.info("Please ensure your text contains enough content.")
        
        if 'results' in st.session_state:
            results = st.session_state.results
            
            # Display metadata and statistics
            st.markdown("---")
            st.markdown("## 📊 Content Analysis")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Sentences Extracted", results['statistics']['total_sentences'])
            with col2:
                st.metric("Tokens Processed", results['statistics']['total_tokens'])
            with col3:
                st.metric("Text Length", f"{len(input_text)} chars")
            
            # Key sentences
            st.markdown("---")
            st.markdown("## 🔑 Key Sentences & Topics")
            for i, item in enumerate(results['key_sentences'][:8], 1):
                with st.expander(f"Topic {i} (Score: {item['score']:.3f})"):
                    st.write(item['sentence'])
            
            # Important keywords
            st.markdown("---")
            st.markdown("## 🏷️ Important Keywords")
            col1, col2, col3 = st.columns(3)
            keywords = results['important_keywords']
            
            for idx, item in enumerate(keywords[:15]):
                col = [col1, col2, col3][idx % 3]
                with col:
                    st.write(f"• **{item['keyword']}** ({item['score']:.3f})")
            
            # Generated Questions
            st.markdown("---")
            st.markdown("## ❓ Auto-Generated Assessment Questions")
            
            st.markdown(f"### 📈 Summary")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("MCQ", results['summary']['mcq_count'])
            with col2:
                st.metric("True/False", results['summary']['true_false_count'])
            with col3:
                st.metric("Fill-in-Blank", results['summary']['fill_blank_count'])
            with col4:
                st.metric("Total", results['summary']['total_questions'])
            
            # Display MCQ Questions
            if results['questions']['mcq']:
                st.markdown("---")
                st.markdown("### 📝 Multiple Choice Questions")
                for i, q in enumerate(results['questions']['mcq']):
                    with st.container():
                        display_mcq(q, i)
                        st.markdown("---")
            
            # Display True/False Questions
            if results['questions']['true_false']:
                st.markdown("---")
                st.markdown("### ✔️ True/False Questions")
                for i, q in enumerate(results['questions']['true_false']):
                    with st.container():
                        display_true_false(q, i)
                        st.markdown("---")
            
            # Display Fill-in-the-blank Questions
            if results['questions']['fill_blank']:
                st.markdown("---")
                st.markdown("### 🎯 Fill in the Blank Questions")
                for i, q in enumerate(results['questions']['fill_blank']):
                    with st.container():
                        display_fill_blank(q, i)
                        st.markdown("---")
            
            # Download results
            st.markdown("---")
            st.markdown("## 💾 Download Results")
            
            results_json = json.dumps(results, indent=2, default=str)
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    label="📥 Download as JSON",
                    data=results_json,
                    file_name="questions_text_input.json",
                    mime="application/json"
                )
            
            with col2:
                # Create a text format for easy viewing
                text_output = f"""# AI-Generated Questions from Text Input

## Content Statistics
- Sentences: {results['statistics']['total_sentences']}
- Tokens: {results['statistics']['total_tokens']}
- Text Length: {len(input_text)} characters

## Key Topics
{chr(10).join(f"• {item['sentence']}" for item in results['key_sentences'][:10])}

## Important Keywords
{chr(10).join(f"• {item['keyword']} ({item['score']:.3f})" for item in results['important_keywords'][:20])}

## MCQ Questions
"""
                for i, q in enumerate(results['questions']['mcq'], 1):
                    text_output += f"\n{i}. {q['question']}\n"
                    for j, opt in enumerate(q['options']):
                        text_output += f"   {chr(65+j)}) {opt}\n"
                    text_output += f"   Answer: {q['correct_answer']}\n"
                
                text_output += "\n## True/False Questions\n"
                for i, q in enumerate(results['questions']['true_false'], 1):
                    text_output += f"\n{i}. {q['question']}\n"
                    text_output += f"   Answer: {q['correct_answer']}\n"
                
                text_output += "\n## Fill in the Blank Questions\n"
                for i, q in enumerate(results['questions']['fill_blank'], 1):
                    text_output += f"\n{i}. {q['question']}\n"
                    for j, opt in enumerate(q['options']):
                        text_output += f"   {chr(65+j)}) {opt}\n"
                    text_output += f"   Answer: {q['correct_answer']}\n"
                
                st.download_button(
                    label="📄 Download as Text",
                    data=text_output,
                    file_name="questions_text_input.txt",
                    mime="text/plain"
                )
    
    else:
        # Show features and examples
        st.markdown("---")
        st.markdown("## ✨ Features")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🔑 Keyword Extraction
            Uses TF-IDF to identify important terms and concepts from the text
            """)
        
        with col2:
            st.markdown("""
            ### 📍 Topic Identification
            Combines BM25 and TF-IDF to find key sentences and topics
            """)
        
        with col3:
            st.markdown("""
            ### ❓ Question Generation
            Auto-creates MCQ, True/False, and Fill-in-blank questions
            """)
        
        st.markdown("---")
        st.info("""
        **How to use:**
        1. Upload a PDF chapter from a textbook
        2. Our system extracts and analyzes the content
        3. Key concepts are identified automatically
        4. Questions are generated for assessment
        5. Download results as JSON or Text
        """)


if __name__ == "__main__":
    main()
