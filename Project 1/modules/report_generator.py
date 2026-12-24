import io
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def results_csv(candidates):
    rows=[]
    for i,c in enumerate(candidates,1): rows.append({'Rank':i,'Name':c['name'],'Email':c['email'],'Score':c['score'],'Matched skills':', '.join(c['matched_skills']),'Missing skills':', '.join(c['missing_skills']),'Education':', '.join(c['education']) or 'Not detected','Experience years':c['experience_years'] if c['experience_years'] is not None else 'Not detected',**{k:v for k,v in c['components'].items()}})
    return pd.DataFrame(rows).to_csv(index=False).encode()

def candidate_pdf(c):
    out=io.BytesIO(); p=canvas.Canvas(out,pagesize=letter); y=750
    lines=[f"Candidate analysis: {c['name']}",f"Email: {c['email']}",f"Overall match: {c['score']}%",f"Component scores: {c['components']}",f"Matched skills: {', '.join(c['matched_skills']) or 'None'}",f"Missing skills: {', '.join(c['missing_skills']) or 'None'}",f"Education: {', '.join(c['education']) or 'Not detected'}",f"Estimated professional experience: {c['experience_years'] if c['experience_years'] is not None else 'Not detected'}"]
    for line in lines: p.drawString(48,y,line[:110]); y-=25
    p.save(); return out.getvalue()
