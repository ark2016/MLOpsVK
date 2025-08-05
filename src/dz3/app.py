import threading
import logging
import json
import os
import redis
from flask import Flask, request, jsonify
from search import initialize_index, search_flat_index, search_hnsw_index

app = Flask(__name__)

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Подключение к Redis (используем имя сервиса "redis" из docker-compose)
redis_host = os.environ.get("REDIS_HOST", "redis")
redis_port = int(os.environ.get("REDIS_PORT", "6379"))
redis_client = redis.Redis(host=redis_host, port=redis_port, db=0)

# Глобальная переменная, сигнализирующая о готовности индекса
index_ready = False

def init_index_background():
    global index_ready
    logger.info("Начало построения индекса...")
    try:
        # Функция инициализации индекса, которая уже построит глобальные переменные в модуле search
        initialize_index()  
        index_ready = True
        logger.info("Индекс успешно построен и готов к работе.")
    except Exception as e:
        logger.exception("Ошибка при построении индекса: %s", e)
        index_ready = False

# Запуск построения индекса в фоновом потоке (daemon)
index_thread = threading.Thread(target=init_index_background, daemon=True)
index_thread.start()

def get_cache_key(index_type, image_url):
    return f"{index_type}:{image_url}"

@app.route("/health", methods=["GET"])
def health():
    # Если индекс ещё не готов – возвращаем код 202, иначе 200
    if index_ready:
        return jsonify({"status": "OK"}), 200
    else:
        return jsonify({"status": "Initializing"}), 202

@app.route('/search/flat-index', methods=['POST'])
def flat_index():
    if not index_ready:
        return jsonify({"error": "Индекс ещё не готов. Повторите запрос позже."}), 503
    try:
        data = request.get_json()
        if not data or "url" not in data:
            return jsonify({"error": "Неверный формат запроса. Ожидается JSON с полем 'url'."}), 400
        image_url = data.get("url")
        cache_key = get_cache_key("flat", image_url)
        cached = redis_client.get(cache_key)
        if cached:
            result = json.loads(cached)
            logger.info("Возвращён результат из кэша для flat-index: %s", image_url)
        else:
            result = search_flat_index(image_url)
            redis_client.set(cache_key, json.dumps(result))
            logger.info("Результат поискового запроса flat-index сохранён в кэше: %s", image_url)
        return jsonify(result)
    except Exception as e:
        logger.exception("Ошибка в /search/flat-index: %s", e)
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

@app.route('/search/hnsw-index', methods=['POST'])
def hnsw_index():
    if not index_ready:
        return jsonify({"error": "Индекс ещё не готов. Повторите запрос позже."}), 503
    try:
        data = request.get_json()
        if not data or "url" not in data:
            return jsonify({"error": "Неверный формат запроса. Ожидается JSON с полем 'url'."}), 400
        image_url = data.get("url")
        cache_key = get_cache_key("hnsw", image_url)
        cached = redis_client.get(cache_key)
        if cached:
            result = json.loads(cached)
            logger.info("Возвращён результат из кэша для hnsw-index: %s", image_url)
        else:
            result = search_hnsw_index(image_url)
            redis_client.set(cache_key, json.dumps(result))
            logger.info("Результат поискового запроса hnsw-index сохранён в кэше: %s", image_url)
        return jsonify(result)
    except Exception as e:
        logger.exception("Ошибка в /search/hnsw-index: %s", e)
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
