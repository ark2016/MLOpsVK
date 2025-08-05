import logging
import time
import os
from typing import List

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from scripts.preprocess import process_url, extract_text
from mistralai import Mistral

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("business_service")

# Проверяем наличие ключа
api_key = os.environ.get("MISTRAL_API_KEY")
if not api_key:
    raise RuntimeError("MISTRAL_API_KEY not set")

# Инициализируем Mistral
client = Mistral(api_key=api_key)

# URL вашего model_service
model_svc = os.getenv("MODEL_SERVICE_URL", "http://model_service:8001")

app = FastAPI(title="Business Logic Service")


class URLRequest(BaseModel):
    url: str = (
        "https://hoff.ru/catalog/spalnya/shkafy_dlya_spalni/shkafy_raspashnye/shkaf_shk_5_id9959543/?articul=80614984"
    )


class TextImageRequest(BaseModel):
    product_text: str = (
        "Title: Сверло по металлу Makita HSS-G 13x295мм (P-63688)\n" \
        "Description: Сверло по металлу Makita HSS-G 13x295мм (P-63688) "
        "предназначено для легированной и нелегированной стали с пределом "
        "прочности вплоть до 950 Н/мм², цветных металлов, нержавеющей стали "
        "и алюминия. Имеет угол заточки 118°. Поверхность модели полирована. "
        "Выполнено из быстрорежущей инструментальной стали методом фрезеровки."
    )
    image_urls: List[str] = [
        "https://www.tmktools.ru/thumbnail/fc/a3/7c/fca37cba912d637c1385e9e6c4c03a6b8612a931_1200_1200.jpg"
    ]


@app.post(
    "/predict_by_url",
    summary="Классификация по URL",
    response_model=dict
)
async def predict_by_url(req: URLRequest):
    """
    Предобработка данных из переданного URL, затем проксирование в модель‑сервис.
    """
    info = process_url(req.url, client, "mistral-small-latest")
    if not info:
        raise HTTPException(status_code=400, detail="Failed to fetch or parse URL")
    text = extract_text(info)

    # Вызов zero-shot сервиса — передаем {"items": [...]}
    resp = requests.post(
        f"{model_svc}/predict",
        json={"items": [{"text": text}]}
    )
    resp.raise_for_status()
    return resp.json()


@app.post(
    "/predict_by_text_image",
    summary="Классификация по тексту и изображениям",
    response_model=dict
)
async def predict_by_text_image(req: TextImageRequest):
    """
    Для каждой картинки получаем описание через Mistral Vision,
    дополняем исходный текст и отправляем в zero-shot модель.
    """
    descriptions = []
    for url in req.image_urls:
        time.sleep(1)  # чтобы не превысить rate limit

        logger.info(f"Запрашиваем описание для URL: {url}")
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Кратко опиши, что на картинке. "
                            "Твой ответ будет использован для классификации товара."
                        )
                    },
                    {"type": "image_url", "image_url": url}
                ]
            }
        ]
        chat_resp = client.chat.complete(
            model="pixtral-large-latest",
            messages=messages
        )
        desc = chat_resp.choices[0].message.content
        logger.info(f"Описание от LLM для {url}: {desc}")

        descriptions.append(desc)

    # 2) Объединяем описания и исходный текст
    combined_desc = " ".join(descriptions)
    combined_text = f"{req.product_text} {combined_desc}"

    # 3) Прокидываем в zero-shot API
    resp = requests.post(
        f"{model_svc}/predict",
        json={"items": [{"text": combined_text}]}
    )
    resp.raise_for_status()
    return resp.json()
