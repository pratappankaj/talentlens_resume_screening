"""Local API and static web frontend for the resume screening system."""
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from modules.jd_analyzer import analyze_job
from modules.resume_parser import parse_resume
from modules.matching_engine import score_candidate
from modules.candidate_ranker import rank_candidates
from modules.report_generator import results_csv, candidate_pdf

ROOT=Path(__file__).resolve().parent
app=FastAPI(title="AI Resume Screening API")
app.mount('/static',StaticFiles(directory=ROOT/'web'),name='static')
SESSIONS={}

class JobInput(BaseModel): text: str

@app.get('/')
def index(): return FileResponse(ROOT/'web'/'index.html')

@app.post('/api/job')
def save_job(body:JobInput):
    if not body.text.strip(): raise HTTPException(400,'Job description cannot be empty.')
    sid=uuid4().hex; req=analyze_job(body.text)
    SESSIONS[sid]={'jd':body.text,'requirements':req,'candidates':[]}
    return {'session_id':sid,'requirements':req}

@app.post('/api/screen/{sid}')
async def screen(sid:str,files:list[UploadFile]=File(...)):
    session=SESSIONS.get(sid)
    if not session: raise HTTPException(404,'Screening session expired. Add the job description again.')
    out=[]; errors=[]
    for f in files:
        try:
            content=await f.read(); candidate=parse_resume(f.filename or 'resume',content)
            out.append(score_candidate(session['jd'],candidate,session['requirements']))
        except Exception as e: errors.append({'file':f.filename,'error':str(e)})
    session['candidates']=rank_candidates(out)
    for i,c in enumerate(session['candidates'],1): c['rank']=i
    return {'candidates':session['candidates'],'errors':errors}

@app.get('/api/results/{sid}')
def results(sid:str):
    session=SESSIONS.get(sid)
    if not session: raise HTTPException(404,'Screening session expired.')
    return {'requirements':session['requirements'],'candidates':session['candidates']}

@app.get('/api/report/{sid}/csv')
def csv_report(sid:str):
    session=SESSIONS.get(sid)
    if not session: raise HTTPException(404,'Screening session expired.')
    from fastapi.responses import Response
    return Response(results_csv(session['candidates']),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=screening-results.csv'})

@app.get('/api/report/{sid}/candidate/{rank}.pdf')
def pdf_report(sid:str,rank:int):
    session=SESSIONS.get(sid)
    if not session or rank<1 or rank>len(session['candidates']): raise HTTPException(404,'Candidate not found.')
    from fastapi.responses import Response
    return Response(candidate_pdf(session['candidates'][rank-1]),media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename=candidate-{rank}.pdf'})
