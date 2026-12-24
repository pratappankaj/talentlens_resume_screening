import re
from pathlib import Path
import fitz
from docx import Document
from .skill_extractor import extract_skills
from .education_extractor import extract_education
from .experience_extractor import estimate_experience

def extract_text(name, content):
    suffix=Path(name).suffix.lower()
    if suffix=='.pdf':
        with fitz.open(stream=content, filetype='pdf') as doc: return '\n'.join(p.get_text() for p in doc)
    if suffix=='.docx':
        import io
        return '\n'.join(p.text for p in Document(io.BytesIO(content)).paragraphs)
    raise ValueError('Only PDF and DOCX resumes are supported.')

def parse_resume(name, content):
    text=extract_text(name,content)
    if not text.strip(): raise ValueError('No readable text was found in this document.')
    email=re.search(r'\b[\w.+-]+@[\w.-]+\.\w+\b',text)
    phone=re.search(r'(?<!\w)(?:\+?\d[\d ().-]{7,}\d)(?!\w)',text)
    first=next((line.strip() for line in text.splitlines() if line.strip()),'')
    name_guess=first[:100] if first and not re.search(r'@|\d{4}',first) else 'Not detected'
    return {'file':name,'name':name_guess,'email':email.group(0) if email else 'Not detected','phone':phone.group(0).strip() if phone else 'Not detected','text':text,'skills':extract_skills(text),'education':extract_education(text),'experience_years':estimate_experience(text)}
