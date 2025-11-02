# ingestion.py
import os
from typing import List
from app.models import Ingredient, NutritionResult
from app.utils import normalize_units, convert_to_grams, lookup_nutrition
from dotenv import load_dotenv
import google.generativeai as genai  # Gemini library

load_dotenv()  # loads variables from .env file
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))  # use Gemini key

EXTRACTION_PROMPT = """
You are an expert nutrition parser.
Extract a JSON array of ingredients from this recipe text.
Each ingredient must have exactly these keys: "name", "amount", and "unit".
If the input is unclear, make a reasonable guess for unit and amount.
Return ONLY a valid JSON array and nothing else — no text, no explanations.

Recipe:
{input}
"""

async def extract_ingredients(text: str) -> List[Ingredient]:
    prompt = EXTRACTION_PROMPT.format(input=text)

    # Gemini 2.5 Flash API call
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    content = response.text.strip()  # plain text response

    #  Extract valid JSON even if Gemini adds extra text
    import re, json
    match = re.search(r'\[.*\]', content, re.DOTALL)
    json_str = match.group(0) if match else "[]"

    try:
        items = json.loads(json_str)
    except Exception:
        items = []

    ingredients = [Ingredient(**i) for i in items]
    return ingredients

async def compute_nutrition(ingredients: List[Ingredient]) -> NutritionResult:
    rows = []
    totals = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0}
    for ing in ingredients:
        grams = convert_to_grams(ing.amount, ing.unit, ing.name)
        nut = lookup_nutrition(ing.name, grams)
        rows.append({"name": ing.name, **nut})
        for k in totals:
            totals[k] += nut.get(k, 0)
    return NutritionResult(ingredients=ingredients, totals=totals, breakdown=rows)
