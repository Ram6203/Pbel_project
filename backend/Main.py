from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import json
from datetime import datetime
import ollama
from serpapi import GoogleSearch

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================
# DATA MODELS
# ==========================

class Profile(BaseModel):
    name: str
    education: str
    experience: str
    role: str
    location: str
    skills: list[str]

TRACK_FILE = "applications.json"

# ==========================
# LLM
# ==========================

def generate_text(prompt):
    response = ollama.chat(
        model="llama3",
        messages=[
            {"role": "system", "content": "You are a professional career assistant"},
            {"role": "user", "content": prompt}
        ],
        stream=False
    )
    return response["message"]["content"]

# ==========================
# RESUME
# ==========================

from fastapi.responses import StreamingResponse

@app.post("/generate-resume")
def generate_resume(profile: Profile):

    def stream_response():
        prompt = f"""
        Create a professional ATS-friendly resume.

        Name: {profile.name}
        Education: {profile.education}
        Skills: {', '.join(profile.skills)}
        Experience: {profile.experience}
        Target Role: {profile.role}
        """

        stream = ollama.chat(
            model="llama3",
            messages=[
                {"role": "system", "content": "You are a resume expert."},
                {"role": "user", "content": prompt}
            ],
            stream=True
        )

        for chunk in stream:
            if "message" in chunk:
                yield chunk["message"]["content"]

    return StreamingResponse(stream_response(), media_type="text/plain")

# ==========================
# JOB SEARCH
# ==========================


@app.post("/search-jobs")
def search_jobs(profile: Profile):

    params = {
        "engine": "google_jobs",
        "q": f"{profile.role} jobs in {profile.location}",
        "hl": "en",
        "api_key": ""
    }

    search = GoogleSearch(params)
    results = search.get_dict()

    jobs = []

    for job in results.get("jobs_results", []):
        jobs.append({
            "title": job.get("title"),
            "company": job.get("company_name"),
            "location": job.get("location"),
            "description": job.get("description", ""),
            "link": job.get("apply_options", [{}])[0].get("link", "")
        })

    return {"jobs": jobs}
#interview
class JobRequest(BaseModel):
    job: dict

@app.post("/interview-questions")
def interview_questions(request: JobRequest):

    def stream_response():
        job = request.job

        prompt = f"""
                 Generate exactly 10 interview questions.
                 
                 - First 5 should be TECHNICAL questions.
                 - Next 5 should be HR / Behavioral questions.
                 - Do NOT generate more than 10.
                 - Number them clearly from 1 to 10.
                 
                 Job Title: {job['title']}
                 Company: {job['company']}
                 """

        stream = ollama.chat(
            model="llama3",
            messages=[
                {"role": "system", "content": "You are an interview coach."},
                {"role": "user", "content": prompt}
            ],
            stream=True
        )

        for chunk in stream:
            if "message" in chunk:
                yield chunk["message"]["content"]

    return StreamingResponse(stream_response(), media_type="text/plain")

@app.post("/skill-gap")
def skill_gap(data: dict):
    user_skills = set(data["user_skills"])
    job_skills = set(data["job_skills"])

    missing = list(job_skills - user_skills)

    return {"missing_skills": missing}


# ==========================
# COVER LETTER
# ==========================

@app.post("/cover-letter")
def cover_letter(data: dict):
    profile = data["profile"]
    job = data["job"]

    prompt = f"""
    Write a professional cover letter.

    Applicant: {profile['name']}
    Applying for: {job['title']}
    Company: {job['company']}
    Skills: {', '.join(profile['skills'])}
    Experience: {profile['experience']}
    """

    letter = generate_text(prompt)
    return {"cover_letter": letter}

# ==========================
# APPLICATION TRACKER
# ==========================

@app.get("/applications")
def get_applications():
    try:
        with open(TRACK_FILE, "r") as f:
            return json.load(f)
    except:
        return []
    #job query

from fastapi.responses import StreamingResponse
import json
class ChatRequest(BaseModel):
    message: str

@app.post("/job-chat")
def job_chat(request: ChatRequest):

    def stream_response():
        stream = ollama.chat(
            model="llama3",
            messages=[
                {"role": "system", "content": "You are a professional career advisor."},
                {"role": "user", "content": request.message}
            ],
            stream=True
        )

        for chunk in stream:
            token = chunk["message"]["content"]
            yield token

    return StreamingResponse(stream_response(), media_type="text/plain")


@app.post("/applications")
def save_application(record: dict):
    try:
        with open(TRACK_FILE, "r") as f:
            data = json.load(f)
    except:
        data = []

    data.append(record)

    with open(TRACK_FILE, "w") as f:
        json.dump(data, f, indent=2)

    return {"status": "saved"}