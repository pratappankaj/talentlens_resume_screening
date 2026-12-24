import re
from .skill_extractor import extract_skills
from .education_extractor import extract_education
from .experience_extractor import required_years

def analyze_job(text):
    skills=extract_skills(text); years=required_years(text); education=extract_education(text)
    return {'required_skills':skills,'preferred_skills':[],'education':education,'required_years':years,'keywords':list(dict.fromkeys(re.findall(r'\b[A-Za-z][A-Za-z+#.-]{2,}\b',text)))[:40],'responsibilities':[x.strip() for x in re.split(r'[\n.;]',text) if len(x.strip())>35][:12]}
