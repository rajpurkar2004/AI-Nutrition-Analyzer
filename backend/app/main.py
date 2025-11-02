# backend/app/main.py
from fastapi import FastAPI
from app.api import router as api_router
from dotenv import load_dotenv
import os
import google.generativeai as genai  # ✅ Gemini import

# Load environment variables
load_dotenv()

# ✅ Configure Gemini using key from .env
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="AI Nutrition Analyzer")
app.include_router(api_router, prefix="/api")

@app.get('/')
async def root():
    return {"status": "ok", "service": "AI Nutrition Analyzer"}
