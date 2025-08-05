# classifier_service/main.py
import json, logging, torch
from functools import lru_cache
from typing import Dict, List, Tuple

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import pipeline

logger = logging.getLogger("classifier")
DEVICE = 0 if torch.cuda.is_available() else -1          # GPU, если есть

# ───────────────────────── taxonomy ──────────────────────────
@lru_cache
def load_tree() -> Dict:
    with open("ru_ecomm_tree_category.json", encoding="utf-8") as f:
        return json.load(f)                              # вложенный словарь

# ───────────────────────── pipeline ──────────────────────────
def load_pipe(device: int):
    logger.info("loading zero-shot on device %s", device)
    return pipeline(
        "zero-shot-classification",
        model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli",
        device=device,
        batch_size=8,
    )

# ───────────────────────── FastAPI ───────────────────────────
app = FastAPI(title="Recursive GPU-fallback classifier")

@app.on_event("startup")
def _startup() -> None:
    try:
        app.state.clf = load_pipe(DEVICE)                # GPU сначала
    except Exception as e:
        logger.warning("GPU unavailable (%s) → fallback CPU", e)
        app.state.clf = load_pipe(-1)                    # CPU
    app.state.tree = load_tree()

class Request(BaseModel):
    text: str
    top_k: int = 1    # для совместимости, но всегда =1 в рекурсии

def _choose(text: str, labels: List[str]) -> Tuple[str, float]:
    """
    Возвращает лучшую метку и её вероятность entailment.
    """
    res = app.state.clf(text, candidate_labels=labels, multi_label=False, top_k=1)
    return res["labels"][0], float(res["scores"][0])

def _recursive(text: str, node: Dict) -> Tuple[str, float]:
    """рекурсивный обход любой глубины"""
    if not isinstance(node, dict) or not node:
        return "ERROR", 0.0

    best_top, score_top = _choose(text, list(node.keys()))
    child = node.get(best_top)

    if isinstance(child, dict) and child:
        best_sub, score_sub = _recursive(text, child)
        path = f"{best_top} > {best_sub}" if best_sub != "ERROR" else best_top
        return path, min(score_top, score_sub)           # conservative score
    elif isinstance(child, list) and child:
        best_leaf, score_leaf = _choose(text, child)
        return f"{best_top} > {best_leaf}", min(score_top, score_leaf)
    else:
        return best_top, score_top

# ───────────────────────── endpoint ──────────────────────────
@app.post("/predict")
def predict(req: Request):
    try:
        path, score = _recursive(req.text, app.state.tree)
        if path == "ERROR":
            raise ValueError("taxonomy traversal failed")
        return {"predictions": [path], "scores": [score]}
    except Exception as e:
        logger.exception("classification error: %s", e)
        raise HTTPException(500, str(e))

