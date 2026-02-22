from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fillerwords import run_full_pipeline

app = FastAPI()

# THIS IS CRITICAL: Allows your Chrome Extension to talk to your Python server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

class TranscriptRequest(BaseModel):
    text: str

@app.post("/clean")
async def clean_transcript(request: TranscriptRequest):
    cleaned_text = run_full_pipeline(request.text)
    return {
        "status": "success",
        "cleaned": cleaned_text
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)