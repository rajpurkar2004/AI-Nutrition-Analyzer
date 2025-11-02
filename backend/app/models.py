# pydantic models
from pydantic import BaseModel
from typing import List, Optional


class Ingredient(BaseModel):
    name: str
    amount: float
    unit: str


class NutritionResult(BaseModel):
    ingredients: List[Ingredient]
    totals: dict # calories, protein, fat, carbs, micros
    breakdown: Optional[List[dict]] = None