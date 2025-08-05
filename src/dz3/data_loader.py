import os
import pandas as pd
import requests
from io import BytesIO
from PIL import Image
import torch
import clip
import numpy as np
import pickle

device = "cuda" if torch.cuda.is_available() else "cpu"

def load_image_urls(parquet_path="data/urls_hw3.parquet", limit=1000):
    """
    Загружает URL изображений из parquet‑файла и возвращает список (ограничиваем первыми limit URL).
    Путь задан относительно рабочей директории (например, /app).
    """
    df = pd.read_parquet(parquet_path)
    urls = df['local_picture'].tolist()
    return urls[:limit]

def download_image(url):
    """
    Скачивает изображение по URL и возвращает объект PIL Image.
    Если не удалось скачать, возвращает None.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return Image.open(BytesIO(response.content)).convert("RGB")
    except Exception as e:
        print(f"Ошибка при скачивании {url}: {e}")
        return None

def compute_embedding(model, preprocess, image):
    """
    Вычисляет эмбеддинг изображения через модель CLIP.
    """
    image_input = preprocess(image).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(image_input)
    embedding = embedding.cpu().numpy()[0]
    # Нормализация эмбеддинга
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    return embedding

def build_index(parquet_path="data/urls_hw3.parquet", limit=1000, embeddings_file="embeddings.pkl"):
    """
    Строит индекс эмбеддингов для изображений:
      - Если сохранённый файл embeddings_file существует, загружает его.
      - Иначе: загружает URL, скачивает изображения, вычисляет эмбеддинги с помощью CLIP, сохраняет результат.
    """
    if os.path.exists(embeddings_file):
        print("Загружаем сохранённый индекс эмбеддингов...")
        with open(embeddings_file, "rb") as f:
            index = pickle.load(f)
        return index

    print("Построение индекса эмбеддингов...")
    # Загрузка модели CLIP (ViT-B/32)
    model, preprocess = clip.load("ViT-B/32", device=device)
    
    urls = load_image_urls(parquet_path, limit)
    index = {}
    for url in urls:
        image = download_image(url)
        if image is None:
            continue
        try:
            emb = compute_embedding(model, preprocess, image)
            index[url] = emb
        except Exception as e:
            print(f"Ошибка при вычислении эмбеддинга для {url}: {e}")
    # Сохраняем индекс на диск
    with open(embeddings_file, "wb") as f:
        pickle.dump(index, f)
    return index
