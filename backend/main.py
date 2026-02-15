from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from threading import Thread
import uuid
import io

# PDF text extraction
from PyPDF2 import PdfReader

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

jobs = {}

def extract_text_from_file(filename, file_bytes):
    if filename.endswith(".txt"):
        return file_bytes.decode('utf-8', errors='ignore')
    elif filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    else:
        return "Cannot display content of this file type."

def process_file(job_id, filename, file_bytes):
    import time
    time.sleep(2)  # simulate processing
    text_content = extract_text_from_file(filename, file_bytes)
    jobs[job_id]["status"] = "completed"
    jobs[job_id]["result"] = text_content

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    job_id = str(uuid.uuid4())
    file_bytes = await file.read()

    jobs[job_id] = {
        "status": "processing",
        "result": None
    }

    Thread(target=process_file, args=(job_id, file.filename, file_bytes)).start()

    return {"job_id": job_id}

@app.get("/status/{job_id}")
def status(job_id: str):
    return jobs.get(job_id, {"error": "Invalid job id"})

@app.get("/result/{job_id}")
def result(job_id: str):
    job = jobs.get(job_id)
    if not job:
        return {"error": "Not found"}
    return {"result": job["result"]}
