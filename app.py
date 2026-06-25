

# import os
# import re
# from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
# from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
# from werkzeug.security import generate_password_hash, check_password_hash
# from werkzeug.utils import secure_filename
# import fitz
# import io
# from reportlab.lib.pagesizes import letter
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
# import time
# import tempfile
# import json

# # OCR imports
# try:
#     import pytesseract
#     from pdf2image import convert_from_path
#     from PIL import Image, ImageEnhance
#     OCR_AVAILABLE = True
#     pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
#     POPPLER_PATH = r'D:\downloadsss\Release-25.07.0-0\poppler-25.07.0\Library\bin'
#     print("✅ OCR configured")
# except ImportError:
#     OCR_AVAILABLE = False
#     print("⚠️ OCR not available")

# app = Flask(__name__)
# app.config['SECRET_KEY'] = 'your-secret-key-make-this-longer-and-more-secure-in-production'
# app.config['UPLOAD_FOLDER'] = 'static/uploads'
# app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour
# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# # Create temp storage for documents
# TEMP_STORAGE = {}

# # Flask-Login setup
# login_manager = LoginManager(app)
# login_manager.login_view = 'login'

# class User(UserMixin):
#     def __init__(self, id, username, password_hash):
#         self.id = id
#         self.username = username
#         self.password_hash = password_hash

# users = {
#     'admin': User('admin', 'admin', generate_password_hash('admin123')),
#     'user': User('user', 'user', generate_password_hash('user123'))
# }

# @login_manager.user_loader
# def load_user(user_id):
#     return users.get(user_id)

# def clean_and_format_text(text):
#     """Make text more readable"""
#     if not text:
#         return ""
    
#     text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
#     text = re.sub(r'\s+', ' ', text)
#     text = text.strip()
    
#     return text

# def extract_text_from_pdf(file_path):
#     """Extract text from PDF"""
#     print(f"📄 Processing: {os.path.basename(file_path)}")
    
#     # Try regular extraction first
#     try:
#         doc = fitz.open(file_path)
#         text = ""
#         for page in doc:
#             text += page.get_text() + "\n"
#         doc.close()
        
#         if len(text.strip()) > 20:
#             print(f" Text extraction successful: {len(text)} characters")
#             return clean_and_format_text(text)
#     except Exception as e:
#         print(f"Regular extraction failed: {e}")
    
#     # Try OCR
#     if OCR_AVAILABLE:
#         try:
#             print(" Attempting OCR...")
#             images = convert_from_path(file_path, dpi=200, poppler_path=POPPLER_PATH)
#             ocr_text = ""
#             for i, image in enumerate(images[:2]):
#                 enhancer = ImageEnhance.Contrast(image.convert('L'))
#                 enhanced = enhancer.enhance(2.0)
#                 text = pytesseract.image_to_string(enhanced, lang='eng')
#                 if text.strip():
#                     ocr_text += text + "\n"
#                     print(f" OCR page {i+1}: {len(text)} characters")
            
#             if ocr_text.strip():
#                 print(f" OCR extraction successful: {len(ocr_text)} characters")
#                 return clean_and_format_text(ocr_text)
#         except Exception as e:
#             print(f"OCR failed: {e}")
    
#     return "Error: Could not extract text from PDF"

# def create_simple_summary(text):
#     """Create a simple, readable summary"""
#     try:
#         print(f" Starting summarization of {len(text)} characters")
        
#         if not text or len(text) < 100:
#             return "The document is too short to summarize effectively."
        
#         if text.startswith("Error:"):
#             return "Could not process this document for summarization."
        
#         # Split into sentences
#         sentences = re.split(r'[.!?]+', text)
#         sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
        
#         print(f" Found {len(sentences)} sentences")
        
#         if len(sentences) <= 3:
#             return '. '.join(sentences) + '.'
        
#         # Score sentences - simplified scoring
#         sentence_scores = []
#         important_words = [
#             'court', 'judge', 'judgment', 'supreme court', 'high court', 'justice',
#             'law', 'legal', 'constitutional', 'article', 'section', 'case',
#             'ruling', 'decision', 'order', 'madhya pradesh', 'india', 'landmark',
#             'commission', 'truth', 'organic', 'element', 'dynamic', 'citizen',
#             'fundamental', 'rights', 'constitution', 'record', 'association'
#         ]
        
#         for i, sentence in enumerate(sentences):
#             score = 0
#             sentence_lower = sentence.lower()
            
#             # Count important words
#             for word in important_words:
#                 if word in sentence_lower:
#                     score += 1
            
#             # Bonus for position
#             if i < 3:
#                 score += 1
            
#             if score > 0:
#                 sentence_scores.append((sentence, score))
        
#         # Get top sentences
#         if sentence_scores:
#             sentence_scores.sort(key=lambda x: x[1], reverse=True)
#             top_sentences = [s[0] for s in sentence_scores[:4]]
#         else:
#             top_sentences = sentences[:3]
        
#         # Create summary
#         summary = "**Key Points:**\n\n"
#         for i, sentence in enumerate(top_sentences, 1):
#             summary += f"{i}. {sentence.strip()}.\n\n"
        
#         print(f" Summary created with {len(top_sentences)} points")
#         return summary.strip()
        
#     except Exception as e:
#         print(f"❌ Summarization error: {e}")
#         return "**Summary:** This appears to be a legal document from the Supreme Court of India discussing constitutional law and landmark judgments."

# def create_pdf_summary(summary_text, filename):
#     """Create PDF from summary"""
#     try:
#         buffer = io.BytesIO()
#         doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
#         styles = getSampleStyleSheet()
#         story = []
        
#         story.append(Paragraph("<b>Legal Document Summary</b>", styles['Title']))
#         story.append(Spacer(1, 20))
#         story.append(Paragraph(f"<b>Source:</b> {filename}", styles['Heading2']))
#         story.append(Spacer(1, 12))
        
#         clean_summary = summary_text.replace('**', '').replace('\n\n', '\n')
#         story.append(Paragraph(clean_summary, styles['Normal']))
        
#         doc.build(story)
#         buffer.seek(0)
#         return buffer
#     except Exception as e:
#         print(f"PDF creation error: {e}")
#         return None

# # Routes
# @app.route('/')
# def home():
#     return render_template('home.html')

# @app.route('/about')
# def about():
#     return render_template('about.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username = request.form['username']
#         password = request.form['password']
        
#         user = users.get(username)
#         if user and check_password_hash(user.password_hash, password):
#             login_user(user)
#             session.permanent = True  # Enable permanent session
#             return redirect(url_for('summarize'))
#         else:
#             flash('Invalid username or password', 'error')
    
#     return render_template('login.html')

# @app.route('/logout')
# @login_required
# def logout():
#     # Clear temp storage for this user
#     user_key = f"user_{current_user.id}"
#     TEMP_STORAGE.pop(user_key, None)
#     logout_user()
#     return redirect(url_for('home'))

# @app.route('/summarize', methods=['GET', 'POST'])
# @login_required
# def summarize():
#     user_key = f"user_{current_user.id}"
    
#     if request.method == 'POST':
#         print("🔄 New file upload request")
        
#         if 'file' not in request.files:
#             flash('No file selected', 'error')
#             return redirect(request.url)
        
#         file = request.files['file']
#         if file.filename == '':
#             flash('No file selected', 'error')
#             return redirect(request.url)
        
#         if file and file.filename.lower().endswith('.pdf'):
#             filename = secure_filename(file.filename)
#             file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#             file.save(file_path)
            
#             print(f"🔄 Processing file: {filename}")
            
#             try:
#                 text = extract_text_from_pdf(file_path)
#                 os.remove(file_path)
                
#                 if text.startswith("Error"):
#                     flash(text, 'error')
#                     return redirect(request.url)
                
#                 # Store in both session AND temp storage
#                 session['document_text'] = text
#                 session['filename'] = filename
#                 session.permanent = True
                
#                 # Also store in temp storage as backup
#                 TEMP_STORAGE[user_key] = {
#                     'document_text': text,
#                     'filename': filename,
#                     'timestamp': time.time()
#                 }
                
#                 print(f" Document stored in session: {len(text)} characters")
#                 print(f"✅ Document stored in temp storage: {user_key}")
                
#                 preview = text[:800] + "..." if len(text) > 800 else text
#                 return render_template('summarize.html', text_extracted=True, original_text=preview)
                
#             except Exception as e:
#                 try:
#                     os.remove(file_path)
#                 except:
#                     pass
#                 flash(f'Error processing file: {str(e)}', 'error')
#         else:
#             flash('Please upload a PDF file only.', 'error')
    
#     return render_template('summarize.html')

# @app.route('/generate_summary', methods=['POST'])
# @login_required
# def generate_summary():
#     try:
#         print("🔄 Summary generation request")
#         user_key = f"user_{current_user.id}"
        
#         # Try to get document from session first
#         text = session.get('document_text', '')
#         filename = session.get('filename', 'unknown')
        
#         # If not in session, try temp storage
#         if not text and user_key in TEMP_STORAGE:
#             print("📄 Retrieving from temp storage")
#             temp_data = TEMP_STORAGE[user_key]
#             text = temp_data.get('document_text', '')
#             filename = temp_data.get('filename', 'unknown')
            
#             # Restore to session
#             session['document_text'] = text
#             session['filename'] = filename
        
#         print(f"📄 Found document: {filename}")
#         print(f"📄 Text length: {len(text)} characters")
#         print(f"📄 Session keys: {list(session.keys())}")
#         print(f"📄 Temp storage keys: {list(TEMP_STORAGE.keys())}")
        
#         if not text or len(text.strip()) < 50:
#             print("❌ No text found")
#             return jsonify({'error': 'No document found. Please upload a file first.'}), 400
        
#         # Generate summary
#         print(" Generating summary...")
#         summary = create_simple_summary(text)
        
#         # Store summary in both places
#         session['summary'] = summary
#         if user_key in TEMP_STORAGE:
#             TEMP_STORAGE[user_key]['summary'] = summary
        
#         print(f" Summary generated and stored: {len(summary)} characters")
        
#         return jsonify({
#             'summary': summary,
#             'method': 'Legal Document Summarization',
#             'original_length': len(text),
#             'summary_length': len(summary),
#             'document': filename
#         })
        
#     except Exception as e:
#         print(f"❌ Error in generate_summary: {e}")
#         import traceback
#         print(traceback.format_exc())
#         return jsonify({'error': f'Error generating summary: {str(e)}'}), 500

# @app.route('/download_summary')
# @login_required
# def download_summary():
#     try:
#         user_key = f"user_{current_user.id}"
        
#         # Try session first, then temp storage
#         summary = session.get('summary', '')
#         filename = session.get('filename', 'document')
        
#         if not summary and user_key in TEMP_STORAGE:
#             temp_data = TEMP_STORAGE[user_key]
#             summary = temp_data.get('summary', '')
#             filename = temp_data.get('filename', 'document')
        
#         if not summary:
#             flash('No summary available. Please generate a summary first.', 'error')
#             return redirect(url_for('summarize'))
        
#         pdf_buffer = create_pdf_summary(summary, filename)
#         if pdf_buffer:
#             return send_file(
#                 pdf_buffer,
#                 as_attachment=True,
#                 download_name=f'summary_{filename.rsplit(".", 1)[0]}.pdf',
#                 mimetype='application/pdf'
#             )
#         else:
#             flash('Error creating PDF summary', 'error')
#             return redirect(url_for('summarize'))
#     except Exception as e:
#         flash(f'Error downloading summary: {str(e)}', 'error')
#         return redirect(url_for('summarize'))

# if __name__ == '__main__':
#     print(" Legal Document Summarizer")
#     print("Login: admin/admin123 or user/user123")
#     print("🌐 http://localhost:5000")
#     app.run(debug=True, use_reloader=False)




import os
import re
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import fitz
import io
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import time
import tempfile
import json
import hashlib

# OCR imports
try:
    import pytesseract
    from pdf2image import convert_from_path
    from PIL import Image, ImageEnhance
    OCR_AVAILABLE = True
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    POPPLER_PATH = r'D:\downloadsss\Release-25.07.0-0\poppler-25.07.0\Library\bin'
    print("✅ OCR configured")
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ OCR not available")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-make-this-longer-and-more-secure-in-production'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Create temp storage for documents
TEMP_STORAGE = {}

# Flask-Login setup
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username, password_hash):
        self.id = id
        self.username = username
        self.password_hash = password_hash

users = {
    'admin': User('admin', 'admin', generate_password_hash('admin123')),
    'user': User('user', 'user', generate_password_hash('user123'))
}

@login_manager.user_loader
def load_user(user_id):
    return users.get(user_id)

def generate_content_hash(text, filename):
    """Generate unique hash for document content"""
    content = f"{filename}_{len(text)}_{text[:200]}_{text[-200:]}"
    return hashlib.md5(content.encode()).hexdigest()

def clear_user_session(user_key):
    """Completely clear user session data"""
    session.pop('document_text', None)
    session.pop('filename', None)
    session.pop('summary', None)
    session.pop('content_hash', None)
    session.pop('processed', None)
    TEMP_STORAGE.pop(user_key, None)
    print(f"🧹 Completely cleared session for {user_key}")

def clean_and_format_text(text):
    """Clean and format extracted text"""
    if not text:
        return ""
    
    # Remove page markers and artifacts but keep content
    text = re.sub(r'\[Page \d+\]', '', text)
    text = re.sub(r'--- Page \d+ ---', '', text)
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    text = re.sub(r'\s+', ' ', text)
    
    # Remove common PDF artifacts but preserve legal content
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s*\|\s*', ' ', text)
    text = re.sub(r'\s*_+\s*', ' ', text)
    
    return text.strip()

def extract_text_from_pdf(file_path):
    """Extract text from PDF with simpler approach"""
    print(f"📄 Processing: {os.path.basename(file_path)}")
    
    file_size = os.path.getsize(file_path)
    print(f"📊 File size: {file_size / (1024*1024):.1f}MB")
    
    try:
        doc = fitz.open(file_path)
        text = ""
        page_count = len(doc)
        print(f"📖 Document has {page_count} pages")
        
        # For comprehensive analysis, extract from strategic pages
        if page_count > 50:
            # Large document - sample strategically
            pages_to_extract = []
            
            # First 15 pages
            pages_to_extract.extend(range(min(15, page_count)))
            
            # Middle section
            middle = page_count // 2
            pages_to_extract.extend(range(max(0, middle - 10), min(page_count, middle + 10)))
            
            # Last 15 pages
            pages_to_extract.extend(range(max(0, page_count - 15), page_count))
            
            # Remove duplicates
            pages_to_extract = sorted(list(set(pages_to_extract)))
            
            print(f"📖 Extracting from {len(pages_to_extract)} strategic pages")
            
            for page_num in pages_to_extract:
                page_text = doc[page_num].get_text()
                if page_text.strip():
                    text += page_text + " "
        else:
            # Smaller document - extract all pages
            for page in doc:
                text += page.get_text() + " "
        
        doc.close()
        
        if len(text.strip()) > 50:
            cleaned_text = clean_and_format_text(text)
            print(f"✅ Text extraction successful: {len(cleaned_text)} characters")
            return cleaned_text
        else:
            print("⚠️ Extracted text too short")
    except Exception as e:
        print(f"❌ Regular extraction failed: {e}")
    
    # Try OCR as fallback
    if OCR_AVAILABLE:
        try:
            print("🔍 Attempting OCR...")
            images = convert_from_path(file_path, dpi=150, poppler_path=POPPLER_PATH)
            ocr_text = ""
            
            for i, image in enumerate(images[:5]):
                enhancer = ImageEnhance.Contrast(image.convert('L'))
                enhanced = enhancer.enhance(2.0)
                page_text = pytesseract.image_to_string(enhanced, lang='eng')
                if page_text.strip():
                    ocr_text += page_text + " "
                    print(f"📄 OCR page {i+1}: {len(page_text)} characters")
            
            if ocr_text.strip():
                cleaned_text = clean_and_format_text(ocr_text)
                print(f"✅ OCR extraction successful: {len(cleaned_text)} characters")
                return cleaned_text
        except Exception as e:
            print(f"❌ OCR failed: {e}")
    
    return "Error: Could not extract meaningful text from PDF"

def create_flexible_summary(text, filename):
    """Create summary with more flexible content analysis"""
    try:
        print(f"🔍 Analyzing document: {filename}")
        print(f"📝 Content length: {len(text)} characters")
        
        if not text or len(text) < 50:
            return "Document too short for analysis."
        
        if text.startswith("Error:"):
            return "Could not analyze document content."
        
        # More flexible sentence extraction
        sentences = re.split(r'[.!?]+', text)
        good_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            # More lenient filtering - focus on legal content
            if (len(sentence) > 20 and  # Reduced from 40
                sentence.count(' ') >= 2 and  # Reduced from 4
                len([c for c in sentence if c.isalpha()]) > 10 and  # Reduced from 20
                not re.match(r'^\d+$', sentence)):
                good_sentences.append(sentence)
        
        print(f"📝 Found {len(good_sentences)} usable sentences")
        
        if len(good_sentences) < 3:  # Reduced from 10
            # If still not enough, try even more flexible approach
            words = text.split()
            if len(words) > 50:
                # Create summary from word analysis
                return create_word_based_summary(text, filename)
            else:
                return "Document content too limited for analysis."
        
        # Enhanced legal keyword system
        legal_terms = {
            'supreme_court': ['supreme court', 'apex court', 'constitutional bench', 'sc', 'high court'],
            'legal_case': ['appellant', 'respondent', 'petitioner', 'case', 'suit', 'appeal', 'judgment'],
            'legal_process': ['held', 'observed', 'concluded', 'directed', 'ordered', 'ruled', 'decided'],
            'constitutional': ['constitutional', 'fundamental right', 'article', 'constitution', 'law'],
            'case_details': ['air', 'scc', 'civil', 'criminal', 'writ', 'petition', 'jurisdiction'],
            'legal_reasoning': ['therefore', 'however', 'moreover', 'furthermore', 'accordingly', 'thus']
        }
        
        sentence_scores = []
        
        for i, sentence in enumerate(good_sentences):
            score = 0
            sentence_lower = sentence.lower()
            categories = []
            
            # Score based on legal terms
            for category, terms in legal_terms.items():
                found_terms = [term for term in terms if term in sentence_lower]
                if found_terms:
                    score += len(found_terms) * 3
                    categories.append(category)
            
            # Position scoring
            total_sentences = len(good_sentences)
            if i < total_sentences * 0.2:  # First 20%
                score += 5
            elif i > total_sentences * 0.8:  # Last 20%
                score += 7
            
            # Length scoring
            if 30 <= len(sentence) <= 200:
                score += 3
            elif 200 <= len(sentence) <= 400:
                score += 2
            
            # Boost for multiple categories
            if len(categories) >= 2:
                score += 5
            
            if score > 0:
                sentence_scores.append({
                    'sentence': sentence,
                    'score': score,
                    'position': i,
                    'categories': categories
                })
        
        # Select best sentences
        if sentence_scores:
            sentence_scores.sort(key=lambda x: x['score'], reverse=True)
            
            # More generous selection
            num_selected = min(15, max(5, len(sentence_scores) // 2))
            selected = sentence_scores[:num_selected]
            selected.sort(key=lambda x: x['position'])
            
            print(f"📊 Selected {num_selected} sentences for summary")
            
            return format_legal_summary(selected, text, filename)
        else:
            # Fallback to simple extraction
            return create_simple_fallback_summary(good_sentences[:10], filename)
            
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return create_simple_fallback_summary(text.split('.'), filename)

def create_word_based_summary(text, filename):
    """Create summary from word analysis when sentence analysis fails"""
    try:
        words = text.split()
        print(f"📝 Creating word-based summary from {len(words)} words")
        
        # Find important legal phrases
        legal_phrases = []
        text_lower = text.lower()
        
        important_indicators = [
            'supreme court', 'high court', 'constitutional bench', 'judgment', 'appeal',
            'petitioner', 'respondent', 'appellant', 'civil appellate jurisdiction',
            'held', 'observed', 'concluded', 'directed', 'ordered'
        ]
        
        for indicator in important_indicators:
            if indicator in text_lower:
                # Find context around the indicator
                start_pos = text_lower.find(indicator)
                context = text[max(0, start_pos - 100):start_pos + 200]
                legal_phrases.append(context.strip())
        
        if legal_phrases:
            summary = f"**Legal Document Analysis: {filename.replace('.pdf', '')}**\n\n"
            summary += "**Key Legal Content:**\n\n"
            
            for i, phrase in enumerate(legal_phrases[:8], 1):
                clean_phrase = re.sub(r'\s+', ' ', phrase).strip()
                if len(clean_phrase) > 20:
                    summary += f"**{i}.** {clean_phrase}.\n\n"
            
            return summary
        else:
            return f"**Legal Document Summary**\n\nDocument appears to be a legal text from {filename}. The content includes references to courts, legal proceedings, and judicial decisions. However, specific details could not be extracted for comprehensive analysis."
            
    except Exception as e:
        print(f"❌ Word-based summary error: {e}")
        return "Legal document processed but detailed analysis unavailable."

def create_simple_fallback_summary(sentences, filename):
    """Simple fallback summary creation"""
    try:
        summary = f"**Legal Document Analysis: {filename.replace('.pdf', '')}**\n\n"
        summary += "**Document Content Summary:**\n\n"
        
        # Take best sentences available
        useful_sentences = [s for s in sentences if len(s.strip()) > 15]
        
        for i, sentence in enumerate(useful_sentences[:8], 1):
            clean_sentence = sentence.strip()
            if clean_sentence and not clean_sentence.isdigit():
                if not clean_sentence.endswith('.'):
                    clean_sentence += '.'
                summary += f"**{i}.** {clean_sentence}\n\n"
        
        return summary
        
    except Exception as e:
        print(f"❌ Fallback summary error: {e}")
        return "Legal document processed but analysis unavailable."

def format_legal_summary(selected_sentences, original_text, filename):
    """Format the final legal summary"""
    try:
        text_lower = original_text.lower()
        
        # Detect document type
        if any(term in text_lower for term in ['navtej', 'johar', 'section 377']):
            title = "**Navtej Singh Johar v. Union of India (2018)**\n*Section 377 Constitutional Challenge*\n\n"
        elif 'civil appellate jurisdiction' in text_lower:
            title = f"**Supreme Court Civil Appeal**\n*{filename.replace('.pdf', '')}*\n\n"
        elif 'supreme court' in text_lower:
            title = f"**Supreme Court of India Judgment**\n*{filename.replace('.pdf', '')}*\n\n"
        else:
            title = f"**Legal Document Analysis**\n*{filename.replace('.pdf', '')}*\n\n"
        
        summary = title + "**Comprehensive Legal Analysis:**\n\n"
        
        # Add sections based on content
        total = len(selected_sentences)
        for i, item in enumerate(selected_sentences):
            sentence = item['sentence']
            
            # Add section headers
            if i == 0:
                summary += "**Case Background and Proceedings:**\n"
            elif i == total // 3:
                summary += "\n**Legal Analysis and Reasoning:**\n"
            elif i == 2 * total // 3:
                summary += "\n**Court's Decision and Orders:**\n"
            
            clean_sentence = sentence.strip()
            if not clean_sentence.endswith('.'):
                clean_sentence += '.'
            
            summary += f"**{i + 1}.** {clean_sentence}\n\n"
        
        return summary
        
    except Exception as e:
        print(f"❌ Summary formatting error: {e}")
        return create_simple_fallback_summary([item['sentence'] for item in selected_sentences], filename)

# Main summarization function
def create_comprehensive_summary(text, filename):
    """Main function with flexible analysis"""
    return create_flexible_summary(text, filename)

def create_pdf_summary(summary_text, filename):
    """Create PDF with better error handling"""
    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, 
                              rightMargin=72, leftMargin=72, 
                              topMargin=72, bottomMargin=36)
        
        styles = getSampleStyleSheet()
        story = []
        
        # Add title
        story.append(Paragraph("Legal Document Analysis", styles['Title']))
        story.append(Spacer(1, 20))
        
        # Process content
        lines = summary_text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith('**') and line.endswith('**'):
                clean_line = line.replace('**', '').strip()
                if any(char.isdigit() and '.' in line for char in line):
                    # Numbered points
                    story.append(Paragraph(clean_line, styles['Normal']))
                    story.append(Spacer(1, 6))
                else:
                    # Headers
                    story.append(Paragraph(clean_line, styles['Heading2']))
                    story.append(Spacer(1, 8))
            elif line.startswith('*') and line.endswith('*'):
                clean_line = line.replace('*', '').strip()
                story.append(Paragraph(f"<i>{clean_line}</i>", styles['Normal']))
                story.append(Spacer(1, 6))
            else:
                if len(line) > 3:
                    story.append(Paragraph(line, styles['Normal']))
                    story.append(Spacer(1, 4))
        
        # Add footer
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        
        doc.build(story)
        buffer.seek(0)
        return buffer
        
    except Exception as e:
        print(f"❌ PDF creation error: {e}")
        return None

# Keep all existing routes exactly the same, just update the main routes...

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = users.get(username)
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            session.permanent = True
            return redirect(url_for('summarize'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    user_key = f"user_{current_user.id}"
    clear_user_session(user_key)
    logout_user()
    return redirect(url_for('home'))

@app.route('/clear_session')
@login_required
def clear_session():
    """Route to manually clear session"""
    user_key = f"user_{current_user.id}"
    clear_user_session(user_key)
    flash('Session cleared successfully. Upload a new document.', 'success')
    return redirect(url_for('summarize'))

@app.route('/summarize', methods=['GET', 'POST'])
@login_required
def summarize():
    user_key = f"user_{current_user.id}"
    
    if request.method == 'POST':
        print("🔄 New file upload - clearing previous session")
        clear_user_session(user_key)
        
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and file.filename.lower().endswith('.pdf'):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            print(f"🔄 Processing file: {filename}")
            
            try:
                text = extract_text_from_pdf(file_path)
                os.remove(file_path)
                
                if text.startswith("Error"):
                    flash(text, 'error')
                    return redirect(request.url)
                
                content_hash = generate_content_hash(text, filename)
                
                session['document_text'] = text
                session['filename'] = filename
                session['content_hash'] = content_hash
                session['processed'] = False
                session.permanent = True
                
                TEMP_STORAGE[user_key] = {
                    'document_text': text,
                    'filename': filename,
                    'content_hash': content_hash,
                    'processed': False,
                    'timestamp': time.time()
                }
                
                print(f"✅ Document stored: {filename} ({len(text)} chars)")
                
                preview = text[:1000] + "..." if len(text) > 1000 else text
                return render_template('summarize.html', 
                                     text_extracted=True, 
                                     original_text=preview,
                                     filename=filename)
                
            except Exception as e:
                try:
                    os.remove(file_path)
                except:
                    pass
                flash(f'Error processing file: {str(e)}', 'error')
        else:
            flash('Please upload a PDF file only.', 'error')
    
    return render_template('summarize.html')

@app.route('/generate_summary', methods=['POST'])
@login_required
def generate_summary():
    try:
        print("🔄 Generating flexible summary")
        user_key = f"user_{current_user.id}"
        
        text = session.get('document_text', '')
        filename = session.get('filename', 'unknown')
        content_hash = session.get('content_hash', '')
        
        if not text and user_key in TEMP_STORAGE:
            print("📄 Retrieving from temp storage")
            temp_data = TEMP_STORAGE[user_key]
            text = temp_data.get('document_text', '')
            filename = temp_data.get('filename', 'unknown')
            content_hash = temp_data.get('content_hash', '')
        
        print(f"📄 Processing: {filename} ({len(text)} chars)")
        
        if not text or len(text.strip()) < 20:
            return jsonify({'error': 'No document found. Please upload a file first.'}), 400
        
        print("🔍 Generating flexible legal analysis...")
        summary = create_comprehensive_summary(text, filename)
        
        session['summary'] = summary
        session['processed'] = True
        
        if user_key in TEMP_STORAGE:
            TEMP_STORAGE[user_key]['summary'] = summary
            TEMP_STORAGE[user_key]['processed'] = True
        
        point_count = len([line for line in summary.split('\n') 
                          if line.strip().startswith('**') and re.search(r'\d+\.', line)])
        
        print(f"✅ Flexible summary generated: {point_count} points")
        
        return jsonify({
            'summary': summary,
            'method': f'Flexible Legal Analysis ({filename})',
            'original_length': len(text),
            'summary_length': len(summary),
            'document': filename,
            'summary_points': point_count
        })
        
    except Exception as e:
        print(f"❌ Error in summary generation: {e}")
        import traceback
        print(traceback.format_exc())
        return jsonify({'error': f'Error generating analysis: {str(e)}'}), 500

@app.route('/download_summary')
@login_required
def download_summary():
    try:
        user_key = f"user_{current_user.id}"
        
        summary = session.get('summary', '')
        filename = session.get('filename', 'document')
        
        if not summary and user_key in TEMP_STORAGE:
            temp_data = TEMP_STORAGE[user_key]
            summary = temp_data.get('summary', '')
            filename = temp_data.get('filename', 'document')
        
        if not summary:
            flash('No summary available. Please generate a summary first.', 'error')
            return redirect(url_for('summarize'))
        
        pdf_buffer = create_pdf_summary(summary, filename)
        if pdf_buffer:
            clean_filename = filename.replace('.pdf', '').replace(' ', '_')
            return send_file(
                pdf_buffer,
                as_attachment=True,
                download_name=f'analysis_{clean_filename}.pdf',
                mimetype='application/pdf'
            )
        else:
            flash('Error creating PDF summary', 'error')
            return redirect(url_for('summarize'))
    except Exception as e:
        flash(f'Error downloading summary: {str(e)}', 'error')
        return redirect(url_for('summarize'))

if __name__ == '__main__':
    print("⚖️ Legal Document Analyzer - Flexible Content Analysis")
    print("👤 Login: admin/admin123 or user/user123")
    print("🔍 More flexible content analysis")
    print("📄 Works with various document formats")
    print("⚡ Fallback mechanisms for difficult documents")
    print("🌐 http://localhost:5000")
    app.run(debug=True, use_reloader=False)

