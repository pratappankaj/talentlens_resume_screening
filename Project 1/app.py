import io
import streamlit as st
import plotly.express as px
from docx import Document
from modules.jd_analyzer import analyze_job
from modules.resume_parser import parse_resume
from modules.matching_engine import score_candidate
from modules.candidate_ranker import rank_candidates
from modules.report_generator import results_csv, candidate_pdf

st.set_page_config(page_title='AI Resume Screening System', page_icon='🧭', layout='wide')
st.title('AI Resume Screening System')
st.caption('Decision support for recruiters. Scores are estimates and require human review.')
for key, default in [('jd',''),('results',[])]:
    if key not in st.session_state: st.session_state[key]=default
page=st.sidebar.radio('Navigation',['Dashboard','Upload Job Description','Upload Resumes','Screening Results','Candidate Analysis','Candidate Comparison','Download Reports'])
if page=='Upload Job Description':
    f=st.file_uploader('Job description (TXT, PDF, DOCX)',type=['txt','pdf','docx'])
    jd=st.text_area('Or paste job description',st.session_state.jd,height=220)
    if f:
        raw=f.getvalue()
        if f.name.endswith('.txt'): jd=raw.decode('utf-8','replace')
        elif f.name.endswith('.pdf'):
            import fitz
            with fitz.open(stream=raw,filetype='pdf') as doc: jd='\n'.join(p.get_text() for p in doc)
        else: jd='\n'.join(p.text for p in Document(io.BytesIO(raw)).paragraphs)
    if st.button('Save job description'): st.session_state.jd=jd
    if st.session_state.jd:
        st.write('Extracted requirements:',analyze_job(st.session_state.jd))
elif page=='Upload Resumes':
    files=st.file_uploader('PDF or DOCX resumes',type=['pdf','docx'],accept_multiple_files=True)
    if st.button('Screen resumes'):
        if not st.session_state.jd: st.error('Upload or paste a job description first.')
        else:
            results=[]
            for f in files or []:
                try: results.append(score_candidate(st.session_state.jd,parse_resume(f.name,f.getvalue()),analyze_job(st.session_state.jd)))
                except Exception as e: st.warning(f'{f.name}: {e}')
            st.session_state.results=rank_candidates(results)
elif page in ('Dashboard','Screening Results'):
    rows=st.session_state.results
    if rows:
        st.metric('Resumes processed',len(rows)); st.metric('Top match',f"{rows[0]['name']} — {rows[0]['score']}%")
        st.dataframe([{'Rank':i,'Name':x['name'],'Email':x['email'],'Score':x['score'],'Matched skills':', '.join(x['matched_skills']),'Missing skills':', '.join(x['missing_skills'])} for i,x in enumerate(rows,1)],use_container_width=True)
        st.plotly_chart(px.bar(x=[x['name'] for x in rows],y=[x['score'] for x in rows],labels={'y':'Match (%)'}),use_container_width=True)
    else: st.info('Add a job description and screen resumes.')
elif page=='Candidate Analysis':
    if st.session_state.results:
        c=st.selectbox('Candidate',st.session_state.results,format_func=lambda x:x['name']); st.metric('Overall match',f"{c['score']}%")
        st.plotly_chart(px.bar(x=list(c['components']),y=[v or 0 for v in c['components'].values()],range_y=[0,100]),use_container_width=True)
        st.write(c)
    else: st.info('No screening results.')
elif page=='Candidate Comparison':
    chosen=st.multiselect('Candidates',st.session_state.results,format_func=lambda x:x['name'])
    if chosen:
        st.dataframe([{'Candidate':c['name'],'Overall':c['score'],**c['components'],'Matched skills':len(c['matched_skills']),'Missing skills':len(c['missing_skills'])} for c in chosen])
elif page=='Download Reports':
    if st.session_state.results:
        st.download_button('Download rankings CSV',results_csv(st.session_state.results),'screening_results.csv','text/csv')
        c=st.selectbox('PDF candidate',st.session_state.results,format_func=lambda x:x['name']); st.download_button('Download candidate PDF',candidate_pdf(c),'candidate_analysis.pdf','application/pdf')
    else: st.info('No reports available yet.')
st.sidebar.caption('Uploaded documents stay in the active session. Human review is required.')
