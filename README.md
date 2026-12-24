# TalentLens : AI Resume Screening & Candidate Ranking

TalentLens is a locally run recruiter workspace for comparing resumes against a job description. It extracts resume information, calculates an explainable relevance score, and presents a ranked shortlist for **human review**. It does not make hiring or rejection decisions.

## Features

- Responsive multi-page web interface with direct candidate profile links
- Job description entry and requirements extraction
- Multiple PDF and DOCX resume uploads
- Extraction of contact details, skills, education, and estimated work experience
- Weighted score using skills (50%), text similarity (25%), experience (15%), and education (10%)
- Proportional redistribution when experience or education criteria are not specified
- Candidate ranking, side-by-side comparison, and score breakdowns
- CSV ranking export and individual candidate PDF reports
- Local processing without paid APIs or cloud services

## Technology

- **Frontend:** HTML, CSS, vanilla JavaScript
- **Backend:** Python, FastAPI, Uvicorn
- **NLP and matching:** scikit-learn TF-IDF and cosine similarity, regular expressions
- **Documents:** PyMuPDF for PDF, python-docx for DOCX
- **Reports:** Pandas CSV, ReportLab PDF

## Project structure

```text
.
├── api.py                  # FastAPI routes and in-memory screening sessions
├── app.py                  # Legacy Streamlit app
├── requirements.txt
├── modules/                # Parsing, extraction, scoring, and report logic
├── data/skills_dictionary.json
├── sample_data/            # Sample job description
└── web/                    # Frontend HTML, styles, and browser JavaScript
```

## Setup and run

Python 3.11 or newer is recommended. From the repository root:

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn api:app --reload
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn api:app --reload
```

Open **http://127.0.0.1:8000** in your browser. Stop the development server with `Ctrl+C`.

## Use the app

1. Choose **New screening**.
2. Paste the job description and save its requirements.
3. Choose multiple PDF or DOCX resumes. You can add files in multiple batches; the selected files remain queued on the page.
4. Click **Run candidate screening**.
5. Review the ranked candidates under **Overview** or **Candidates**.
6. Select a candidate to open their detailed profile and score breakdown.
7. Use **Compare** to inspect multiple candidates side by side.
8. Download an individual candidate report from their profile. Download the full CSV report at `http://127.0.0.1:8000/api/report/<session_id>/csv` while the screening session is active.

Sample job description: `sample_data/sample_job_description.txt`. Candidate resumes are intentionally not fabricated or bundled; create or provide your own PDF or DOCX files for testing.

## Scoring and fairness

The default component weights are skills 50%, job text similarity 25%, experience 15%, and education 10%. If the job description does not specify education or experience, those components are excluded and the remaining weights are normalized. Matching scores are algorithmic estimates and can be affected by resume wording and document formatting.

The scorer does not use names, email addresses, phone numbers, or sensitive personal attributes. Recruiters should verify extracted details and assess candidates using a consistent, job-related process. Never use the score as an automatic hiring or rejection rule.

## Privacy and limitations

- Uploaded documents are processed in memory and are not saved to disk by the app.
- Screening sessions are stored in the server process memory and are cleared when the server restarts. This prototype is intended for local use, not multi-user production deployment.
- Image-only/scanned PDFs may yield no text because OCR is not included.
- Name, education, and employment-date extraction are heuristic and should be verified against the original document.
- Experience estimation from date ranges can be approximate and may not distinguish overlapping roles or part-time work reliably.
- The skill dictionary is editable at `data/skills_dictionary.json`.

## Legacy Streamlit interface

The earlier Streamlit interface remains available:

```bash
python -m streamlit run app.py
```

For the current multi-page frontend, use the FastAPI command shown above.
