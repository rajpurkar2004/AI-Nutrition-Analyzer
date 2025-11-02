# utils.py
from typing import Tuple

def normalize_units(unit:str)->str:
    unit = unit.lower().strip()
    # basic normalization
    mapping = {"tsp":"teaspoon","tbsp":"tablespoon","g":"gram","kg":"kilogram","cup":"cup"}
    return mapping.get(unit, unit)

# simple unit conversion (extendable)
UNIT_TO_GRAMS = {
    'gram': lambda v, name: v,
    'kilogram': lambda v, name: v*1000,
    'milligram': lambda v, name: v/1000,
    'ounce': lambda v, name: v*28.3495,
    'pound': lambda v, name: v*453.592,
}

COMMON_VOLUME_TO_GRAMS = {
    'cup': 240, 'tablespoon': 15, 'teaspoon': 5
}

def convert_to_grams(amount: float, unit: str, name: str) -> float:
    u = normalize_units(unit)
    if u in UNIT_TO_GRAMS:
        return UNIT_TO_GRAMS[u](amount, name)
    if u in COMMON_VOLUME_TO_GRAMS:
        # naive: use average density 1 g/ml; for specific ingredients, override
        return amount * COMMON_VOLUME_TO_GRAMS[u]
    # fallback
    return amount

# lookup_nutrition uses a small local DB
import csv, os
NUTRITION_DB = {}
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'food_db.csv')
if os.path.exists(DB_PATH):
    import pandas as pd
    df = pd.read_csv(DB_PATH)
    for _, r in df.iterrows():
        NUTRITION_DB[r['name'].lower()] = r.to_dict()


def lookup_nutrition(name:str, grams:float) -> dict:
    key = name.lower()
    if key in NUTRITION_DB:
        row = NUTRITION_DB[key]
        factor = grams / (row.get('serving_g',100))
        return {
            'calories': row.get('calories',0)*factor,
            'protein': row.get('protein',0)*factor,
            'fat': row.get('fat',0)*factor,
            'carbs': row.get('carbs',0)*factor,
        }
    # default macro estimate (very rough)
    return {
        'calories': grams * 2,  # crude
        'protein': grams * 0.02,
        'fat': grams * 0.01,
        'carbs': grams * 0.2,
    }