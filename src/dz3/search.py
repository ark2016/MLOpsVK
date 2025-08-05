import numpy as np
import hnswlib
import torch
import clip
from PIL import Image
from io import BytesIO
import requests

from data_loader import build_index, download_image, compute_embedding

# Определяем устройство и загружаем модель CLIP для запросов
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

# Загружаем или строим индекс эмбеддингов (с ограничением, например, 1000 изображений)
print("Загружаем индекс изображений...")
index_dict = build_index()  # Использует путь "data/urls_hw3.parquet"
urls = list(index_dict.keys())
embeddings = np.array(list(index_dict.values()))
dim = embeddings.shape[1]

# Построение HNSW индекса с использованием hnswlib
print("Построение HNSW индекса...")
hnsw_index = hnswlib.Index(space='cosine', dim=dim)
hnsw_index.init_index(max_elements=len(urls), ef_construction=200, M=16)
hnsw_index.add_items(embeddings, list(range(len(urls))))
hnsw_index.set_ef(50)  # Параметр для поиска

def compute_query_embedding(image_url):
    """
    Скачивает изображение по URL и вычисляет его эмбеддинг через CLIP.
    """
    image = download_image(image_url)
    if image is None:
        return None
    image_input = preprocess(image).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(image_input)
    embedding = embedding.cpu().numpy()[0]
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    return embedding

def search_flat_index(image_url, top_k=10):
    """
    Брутфорс-поиск по всем эмбеддингам.
    """
    query_emb = compute_query_embedding(image_url)
    if query_emb is None:
        return []
    # Вычисляем косинусное сходство для всех эмбеддингов
    sims = np.dot(embeddings, query_emb)
    top_indices = np.argsort(-sims)[:top_k]
    return [urls[i] for i in top_indices]

def search_hnsw_index(image_url, top_k=10):
    """
    Поиск с использованием HNSW индекса.
    """
    query_emb = compute_query_embedding(image_url)
    if query_emb is None:
        return []
    labels, distances = hnsw_index.knn_query(query_emb, k=top_k)
    # labels[0] – индексы наиболее похожих элементов
    return [urls[i] for i in labels[0]]

def initialize_index():
    """
    Функция инициализации индекса, вызываемая при старте сервиса.
    Она просто выполняет импорт модулей, чтобы глобальные переменные (index_dict, hnsw_index, embeddings) были построены.
    """
    # Здесь инициализация уже выполнена при импортировании модуля, так что только выводим
    print("Инициализация индекса завершена.")
