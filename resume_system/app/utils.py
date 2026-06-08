import re
import os

def extract_text_from_file(filepath):
    """Extract text from PDF or DOCX file."""
    ext = os.path.splitext(filepath)[1].lower()
    text = ""
    try:
        if ext == '.pdf':
            import PyPDF2
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
        elif ext in ['.docx', '.doc']:
            import docx
            doc = docx.Document(filepath)
            for para in doc.paragraphs:
                text += para.text + "\n"
        elif ext == '.txt':
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
    except Exception as e:
        print(f"Error extracting text: {e}")
    return text.lower()

def calculate_match_score(resume_text, job_skills):
    """Calculate keyword match score between resume and job skills."""
    if not resume_text or not job_skills:
        return 0.0

    skills_list = [s.strip().lower() for s in job_skills.split(',') if s.strip()]
    if not skills_list:
        return 0.0

    matched = 0
    for skill in skills_list:
        if skill in resume_text:
            matched += 1

    score = (matched / len(skills_list)) * 100
    return round(score, 1)

def get_matched_keywords(resume_text, job_skills):
    """Return list of matched and unmatched keywords."""
    skills_list = [s.strip().lower() for s in job_skills.split(',') if s.strip()]
    matched = [s for s in skills_list if s in resume_text]
    unmatched = [s for s in skills_list if s not in resume_text]
    return matched, unmatched
