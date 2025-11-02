# api.py
from fastapi import APIRouter, Body
from app.ingestion import extract_ingredients, compute_nutrition
from app.models import NutritionResult
from dotenv import load_dotenv
import google.generativeai as genai
import os

# Load Gemini key
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

router = APIRouter()


# --- Analyze nutritional content ---
@router.post('/analyze', response_model=NutritionResult)
async def analyze(text: str = Body(..., embed=True)):
    ingredients = await extract_ingredients(text)
    result = await compute_nutrition(ingredients)
    return result


# --- NEW: Semantic nutrition Q&A ---
@router.post('/agent/semantic')
async def semantic_search(query: str = Body(..., embed=True)):
    """
    Gemini-powered semantic search.
    Example: 'What are good high-protein vegetarian breakfasts?'
    """
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""
    You are a knowledgeable nutrition assistant.
    Provide helpful, evidence-based advice about: "{query}"
    - Keep it concise (3–6 sentences)
    - Focus on practical, real-world nutrition guidance
    """
    response = model.generate_content(prompt)
    return {"answer": response.text}


# --- Smart ingredient swapper ---
@router.post('/agent/swap')
async def swap_ingredient(
    text: str = Body(..., embed=True),
    constraint: str = Body('', embed=False)
):
    """
    Suggest ingredient swaps in the given recipe
    based on a specific dietary constraint.
    """
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""
    You are a culinary nutritionist.
    Suggest healthy ingredient swaps for this recipe while meeting the constraint:
    "{constraint}"

    Recipe:
    {text}

    Respond in concise, bullet-point form like:
    - Replace X with Y (reason)
    - Replace A with B (reason)
    """
    response = model.generate_content(prompt)
    return {"suggestion": response.text}
