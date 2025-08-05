from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from transformers import pipeline
import json
import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.DEBUG)

app = FastAPI(title="Zero-Shot Model Service")


# Схема одного элемента входного запроса
class Item(BaseModel):
    text: str = "Качественный увлажняющий крем для лица"


# Обёртка для всего запроса (пакет из элементов)
class PredictRequest(BaseModel):
    items: List[Item] = [
        Item(text="Качественный увлажняющий крем для лица"),
        Item(text="Тур в Италию на 7 дней")
    ]


# Ответ модели
class PredictResponse(BaseModel):
    predictions: List[str]

# Calculate project root and path to taxonomy file in tests directory
project_root = Path(__file__).parent.parent.parent
json_path = project_root / 'tests' / 'ru_ecomm_tree_category.json'

logging.debug(f"Looking for taxonomy file at: {json_path}")

try:
    with open(json_path, encoding='utf-8') as f:
        taxonomy = json.load(f)
except FileNotFoundError as e:
    raise FileNotFoundError(
        f"Could not find ru_ecomm_tree_category.json at {json_path}. "
        "Please ensure the file is present in the project's data directory."
    ) from e

# Инициализируем zero-shot классификатор
classifier = pipeline(
    "zero-shot-classification",
    model="joeddav/xlm-roberta-large-xnli",
    use_fast=False
)


def recursive_classification(text: str, taxonomy: dict) -> str:
    if not isinstance(taxonomy, dict):
        return ""
    top_labels = list(taxonomy.keys())
    if not top_labels:
        return "ERROR"
    logging.debug("\n*10")
    logging.debug(top_labels)
    top_res = classifier(text, candidate_labels=top_labels)
    logging.debug("\n*10")
    logging.debug(top_res)
    best_top = top_res["labels"][0]
    sub = taxonomy.get(best_top)
    if sub:
        if isinstance(sub, dict):
            sub_labels = list(sub.keys())
        elif isinstance(sub, list):
            sub_labels = sub
        else:
            sub_labels = []
        if sub_labels:
            sub_res = classifier(text, candidate_labels=sub_labels)
            best_sub = sub_res["labels"][0]
            deeper = ""
            if isinstance(sub, dict) and sub.get(best_sub):
                deeper = recursive_classification(text, sub[best_sub])
            return f"{best_top} > {best_sub}" + (f" > {deeper}" if deeper else "")
    return best_top


@app.get("/health", summary="Проверка статуса сервиса")
async def health():
    if classifier:
        return {"status": "ok"}
    raise HTTPException(status_code=503, detail="Model not loaded")


@app.post("/predict", response_model=PredictResponse, summary="Zero-shot классификация текста")
async def predict(req: PredictRequest):
    """
    Принимает пакет текстов, возвращает список предсказаний.
    """
    texts = [it.text for it in req.items]
    preds = [recursive_classification(t, taxonomy) for t in texts]
    return {"predictions": preds}
