import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .text_preprocessing import preprocess_text

def score_candidate(jd, candidate, requirements):
    wanted=requirements['required_skills']; have=candidate['skills']
    skill=100*len(set(wanted)&set(have))/len(wanted) if wanted else 0
    docs=[preprocess_text(jd),preprocess_text(candidate['text'])]
    text=float(cosine_similarity(TfidfVectorizer().fit_transform(docs))[0,1]*100) if any(docs) else 0
    req= requirements['required_years']; exp=candidate['experience_years']
    exp_score=(min(100,100*exp/req) if exp is not None else 0) if req else None
    degrees=requirements['education']; edu=(100 if set(degrees)&set(candidate['education']) else 0) if degrees else None
    components={'skills':skill,'text_similarity':text,'experience':exp_score,'education':edu}
    weights={'skills':.50,'text_similarity':.25,'experience':.15,'education':.10}
    active=[k for k,v in components.items() if v is not None]
    final=sum(components[k]*weights[k] for k in active)/sum(weights[k] for k in active) if active else 0
    return {**candidate,'components':components,'score':round(float(np.clip(final,0,100)),1),'matched_skills':sorted(set(wanted)&set(have)),'missing_skills':sorted(set(wanted)-set(have))}
