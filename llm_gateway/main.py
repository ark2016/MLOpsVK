import os
import time
from itertools import cycle
from typing import List, Tuple

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# --------------------------------------------------------------------------- #
#  Конфигурация
# --------------------------------------------------------------------------- #

MISTRAL_KEY = os.getenv("MISTRAL_API_KEY")

LOCAL_URLS: List[Tuple[str, str]] = [
    ("local-1", "http://llama:8080/v1/chat/completions"),
]

MISTRAL_URL = ("mistral", "https://api.mistral.ai/v1/chat/completions")

BACKENDS_LIST = LOCAL_URLS + [MISTRAL_URL]
BACKENDS = cycle(BACKENDS_LIST)

RATE_LIMIT = {"mistral": 6}   # бесплатный тариф
WINDOW_SEC = 1.0

hits: dict[str, List[float]] = {}

# --------------------------------------------------------------------------- #
#  FastAPI
# --------------------------------------------------------------------------- #

app = FastAPI(title="LLM-Gateway")

class ChatRequest(BaseModel):
    messages: List[dict]

@app.on_event("startup")
async def startup() -> None:
    app.state.client = httpx.AsyncClient(timeout=120)

@app.on_event("shutdown")
async def shutdown() -> None:
    await app.state.client.aclose()

# --------------------------------------------------------------------------- #
#  Помощники
# --------------------------------------------------------------------------- #

def allowed(tag: str) -> bool:
    now = time.time()
    hits.setdefault(tag, [])
    # убираем старые
    hits[tag] = [t for t in hits[tag] if now - t < WINDOW_SEC]
    return len(hits[tag]) < RATE_LIMIT.get(tag, 999)

async def call_backend(name: str, url: str, payload: dict) -> dict:
    headers = {"Authorization": f"Bearer {MISTRAL_KEY}"} if name == "mistral" else {}
    resp = await app.state.client.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()

# --------------------------------------------------------------------------- #
#  Endpoint: chat
# --------------------------------------------------------------------------- #

SYSTEM_PROMPT = '''Ты — эксперт по веб-скрапингу и извлечению данных. Твоя задача — из текста страницы найти **только основной товар** и вывести его название и описание в формате Markdown. Игнорируй любые сопутствующие, рекламные или сторонние товары.

Порядок действий:
1. Определи название главного товара (обычно в самом большом заголовке или около него).
2. Собери все абзацы, описывающие именно этот товар (отмеченные как “описание”, “характеристики”, “преимущества” и т. п.).
3. Не включай отзывы, ссылки на похожие товары, блоки “Вам может понравиться” и прочие посторонние элементы.
4. Выведи результат строго так:

```markdown
# Название товара

Описание товара...
```
'''

@app.post("/chat")
async def chat(req: ChatRequest) -> dict:
    """
    Round-robin по локальным Llama-серверам и Mistral с системным промптом
    """
    # Собираем единый prompt: системное сообщение + пользовательский текст
    if not req.messages:
        raise HTTPException(400, "No messages provided")
    user_text = req.messages[-1].get('content', '')
    # формируем сообщения
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": user_text}
    ]

    base_payload = {
        "messages": messages,
        "stream": False,
        "max_tokens": 256,
    }

    # ходим по бэкендам
    for _ in range(len(BACKENDS_LIST)):
        name, url = next(BACKENDS)

        if not allowed(name):
            continue
        hits[name].append(time.time())

        # доп. поля для Mistral
        if name == "mistral":
            payload = {**base_payload, "model": "mistral-small-latest"}
        else:
            payload = base_payload.copy()

        try:
            return await call_backend(name, url, payload)

        except httpx.HTTPStatusError as e:
            raise HTTPException(e.response.status_code, e.response.text)
        except Exception as e:
            logger = app.logger if hasattr(app, 'logger') else print
            logger(f"backend {name} failed: {e}")
            continue

    raise HTTPException(429, "All LLM back-ends are throttled or unavailable")

